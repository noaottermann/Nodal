"""Tests pour le formatage des unités (SI, Ingénierie, Compact)."""

import pytest

from utils.units import (
    DEFAULT_UNIT_MODE,
    SI_PREFIXES,
    UNIT_MODE_COMPACT,
    UNIT_MODE_ENG,
    UNIT_MODE_SI,
    format_value,
    get_unit_mode,
    set_unit_mode,
)


def test_default_unit_mode_is_si() -> None:
    set_unit_mode(DEFAULT_UNIT_MODE)
    assert get_unit_mode() == UNIT_MODE_SI


def test_invalid_unit_mode_raises() -> None:
    with pytest.raises(ValueError):
        set_unit_mode("invalid")


def test_si_formatting() -> None:
    assert format_value(20000, "V", mode=UNIT_MODE_SI) == "20000 V"
    assert format_value(0.0045, "A", mode=UNIT_MODE_SI) == "0.0045 A"
    assert format_value(0.0, "V", mode=UNIT_MODE_SI) == "0 V"


def test_engineering_formatting() -> None:
    assert format_value(20000, "V", mode=UNIT_MODE_ENG) == "20 kV"
    assert format_value(0.0045, "A", mode=UNIT_MODE_ENG) == "4.5 mA"
    assert format_value(0.4, "V", mode=UNIT_MODE_ENG) == "400 mV"
    assert format_value(4700, "Ω", mode=UNIT_MODE_ENG) == "4.7 kΩ"


def test_engineering_all_prefixes_quetta_to_quecto() -> None:
    for exp, prefix in SI_PREFIXES:
        val = 5.0 * (10.0 ** exp)
        expected = f"5 {prefix}V" if prefix else "5 V"
        assert format_value(val, "V", mode=UNIT_MODE_ENG) == expected


def test_compact_formatting() -> None:
    assert format_value(20000, "V", mode=UNIT_MODE_COMPACT) == "20kV"
    assert format_value(0.0045, "A", mode=UNIT_MODE_COMPACT) == "4.5mA"
    assert format_value(4700, "Ω", mode=UNIT_MODE_COMPACT) == "4k7Ω"
    assert format_value(10000, "Ω", mode=UNIT_MODE_COMPACT) == "10kΩ"
    assert format_value(0.4, "V", mode=UNIT_MODE_COMPACT) == "400mV"
