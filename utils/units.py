"""
Utilitaire de formatage des valeurs électriques selon le mode d'unités choisi :
- SI : unités de base sans préfixe (ex: 20000 V, 0.0045 A)
- Ingénierie (eng) : préfixes multiples de 10^3 de Quetta (10^30) à Quecto (10^-30) (ex: 20 kV, 4.5 mA)
- Compact (compact) : écriture raccourcie sans espace (ex: 20kV, 4.5mA, 4k7Ω)
"""

from __future__ import annotations

import math
from typing import Optional

UNIT_MODE_SI = "si"
UNIT_MODE_ENG = "eng"
UNIT_MODE_COMPACT = "compact"
VALID_UNIT_MODES = (UNIT_MODE_SI, UNIT_MODE_ENG, UNIT_MODE_COMPACT)
DEFAULT_UNIT_MODE = UNIT_MODE_SI

# Préfixes SI multiples de 10^3, de Quetta (10^30) à Quecto (10^-30)
SI_PREFIXES: tuple[tuple[int, str], ...] = (
    (30, "Q"),
    (27, "R"),
    (24, "Y"),
    (21, "Z"),
    (18, "E"),
    (15, "P"),
    (12, "T"),
    (9, "G"),
    (6, "M"),
    (3, "k"),
    (0, ""),
    (-3, "m"),
    (-6, "µ"),
    (-9, "n"),
    (-12, "p"),
    (-15, "f"),
    (-18, "a"),
    (-21, "z"),
    (-24, "y"),
    (-27, "r"),
    (-30, "q"),
)

_current_unit_mode: str = DEFAULT_UNIT_MODE
_current_precision: int = 4
_scientific_notation: bool = False


def get_precision() -> int:
    """Retourne la précision d'affichage des valeurs numériques."""
    return _current_precision


def set_precision(precision: int) -> int:
    """Définit la précision d'affichage (entre 1 et 10) et la retourne."""
    global _current_precision
    _current_precision = max(1, min(10, int(precision)))
    return _current_precision


def get_scientific_notation() -> bool:
    """Indique si la notation scientifique forcée est activée."""
    return _scientific_notation


def set_scientific_notation(enabled: bool) -> bool:
    """Active ou désactive la notation scientifique forcée."""
    global _scientific_notation
    _scientific_notation = bool(enabled)
    return _scientific_notation


def get_unit_mode() -> str:
    """Retourne le mode d'unités actif ('si', 'eng' ou 'compact')."""
    return _current_unit_mode


def set_unit_mode(mode: str) -> str:
    """Définit le mode d'unités actif et le retourne."""
    global _current_unit_mode
    normalized = mode.strip().lower()
    if normalized not in VALID_UNIT_MODES:
        raise ValueError(f"Mode d'unités invalide : {mode!r}. Attendu : {VALID_UNIT_MODES}")
    _current_unit_mode = normalized
    return _current_unit_mode


def _format_number(val: float, precision: Optional[int] = None) -> str:
    """Formate un nombre flottant proprement sans zéros inutiles."""
    if precision is None:
        precision = _current_precision
    if val == 0.0:
        return "0"
    if _scientific_notation:
        return f"{val:.{max(0, precision - 1)}e}"
    formatted = f"{val:.{precision}g}"
    if "e" not in formatted and "E" not in formatted and "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return formatted


def _find_eng_prefix(value: float) -> tuple[float, str]:
    """Retourne (valeur_mise_a_lechelle, symbole_prefixe) pour le mode ingénierie."""
    if value == 0.0 or not math.isfinite(value):
        return value, ""

    abs_val = abs(value)
    exp = int(math.floor(math.log10(abs_val) / 3.0) * 3)
    exp = max(-30, min(30, exp))

    prefix = ""
    for p_exp, p_sym in SI_PREFIXES:
        if p_exp == exp:
            prefix = p_sym
            break

    scaled = value / (10.0 ** exp)
    # Gère les cas limites d'arrondi (ex: 999.9999 -> 1000)
    if abs(scaled) >= 1000.0 and exp < 30:
        exp += 3
        for p_exp, p_sym in SI_PREFIXES:
            if p_exp == exp:
                prefix = p_sym
                break
        scaled = value / (10.0 ** exp)

    return scaled, prefix


def format_value(
    value: float,
    unit: str = "",
    mode: Optional[str] = None,
    precision: Optional[int] = None,
) -> str:
    """Formate une valeur numérique avec son unité selon le mode actif."""
    active_mode = _current_unit_mode if mode is None else mode
    if active_mode not in VALID_UNIT_MODES:
        active_mode = DEFAULT_UNIT_MODE

    eff_precision = _current_precision if precision is None else precision

    if not math.isfinite(value):
        return f"{value} {unit}".strip()

    # Normalise -0.0 en 0.0
    if value == 0.0:
        value = 0.0

    if active_mode == UNIT_MODE_SI:
        # En mode SI, on respecte la notation scientifique si activee
        if value == 0.0:
            num_str = "0"
        elif _scientific_notation:
            num_str = _format_number(value, precision=eff_precision)
        elif 1e-6 <= abs(value) < 1e9:
            num_str = f"{value:.{eff_precision}f}".rstrip("0").rstrip(".")
            if num_str == "-0":
                num_str = "0"
        else:
            num_str = _format_number(value, precision=eff_precision)
        return f"{num_str} {unit}".strip() if unit else num_str

    scaled, prefix = _find_eng_prefix(value)
    num_str = _format_number(scaled, precision=eff_precision)

    if active_mode == UNIT_MODE_ENG:
        suffix = f"{prefix}{unit}"
        return f"{num_str} {suffix}".strip() if suffix else num_str

    # Mode COMPACT : pas d'espace, et notation RKM (ex: 4k7Ω) pour les résistances avec préfixe
    if unit == "Ω" and prefix and "." in num_str:
        rkm = num_str.replace(".", prefix, 1)
        return f"{rkm}{unit}"

    return f"{num_str}{prefix}{unit}"
