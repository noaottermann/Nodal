import pytest
from model.circuit import Circuit
from model.components import (
    Resistor, VoltageSourceDC, VoltageSourceAC,
    CurrentSourceDC, CurrentSourceAC, Ground
)

def test_remove_node_cleans_connections():
    """Vérifie que la suppression d'un nœud détruit également les fils et composants connectés."""
    circuit = Circuit()
    n1 = circuit.create_node(0, 0)
    n2 = circuit.create_node(100, 0)

    # Créer un fil entre les deux
    wire = circuit.create_wire(n1, n2)
    assert wire.id in circuit.wires

    # Créer un composant rattaché aux nœuds
    resistor = Resistor(1, n1, n2)
    circuit.add_dipole(resistor)
    assert resistor.id in circuit.dipoles

    # Supprimer le nœud n1
    circuit.remove_node(n1.id)

    # Le nœud n1 ne doit plus exister
    assert n1.id not in circuit.nodes

    # Le fil connecté à n1 doit avoir été supprimé
    assert wire.id not in circuit.wires

    # La résistance connectée à n1 doit avoir été supprimée
    assert resistor.id not in circuit.dipoles


def test_unified_sources_polymorphism():
    """Vérifie que les classes VoltageSourceDC/AC héritent bien de VoltageSource et gèrent les états."""
    from model.components import VoltageSource, CurrentSource

    # Tension
    v_dc = VoltageSourceDC(1, None, None, dc_voltage=7.5)
    v_ac = VoltageSourceAC(2, None, None, amplitude=12.0)

    assert isinstance(v_dc, VoltageSource)
    assert isinstance(v_ac, VoltageSource)

    # Vérifier les états via get_state()
    assert v_dc.get_state() == "dc"
    assert v_ac.get_state() == "ac"

    assert v_dc.get_dc_value() == 7.5
    assert v_ac.get_dc_value() == 0.0  # L'analyse AC ne doit pas renvoyer de DC value en mode AC
    assert v_ac.amplitude == 12.0

    # Courant
    i_dc = CurrentSourceDC(3, None, None, dc_current=1.5)
    i_ac = CurrentSourceAC(4, None, None, amplitude=5.0)

    assert isinstance(i_dc, CurrentSource)
    assert isinstance(i_ac, CurrentSource)

    # Vérifier les états via get_state()
    assert i_dc.get_state() == "dc"
    assert i_ac.get_state() == "ac"

    assert i_dc.get_dc_value() == 1.5
    assert i_ac.get_dc_value() == 0.0


def test_ground_disconnect():
    """Vérifie que déconnecter un Ground remet is_ground du nœud à False."""
    circuit = Circuit()
    node = circuit.create_node(0, 0)

    ground = Ground(1, node)
    circuit.add_dipole(ground)

    assert node.is_ground is True

    # Supprimer ou déconnecter le ground
    circuit.remove_dipole(ground.id)

    assert node.is_ground is False


def test_control_current_from_state_fixed():
    """Vérifie que _control_current_from_state retourne 0.0 par défaut pour les types inconnus."""
    from solver.base_solver import BaseSolver

    solver = BaseSolver()
    resistor = Resistor(1, None, None)

    val = solver._control_current_from_state(
        None, resistor, {}, {}, 0, [], {}
    )
    assert val == 0.0


def test_update_dependent_source_current_fixed():
    """Vérifie la valeur de retour de update_dependent_source_current pour les sources contrôlées."""
    from solver.utils import MatrixStamper
    from model.components import (
        CurrentControlledCurrentSource, VoltageSourceDC
    )

    circuit = Circuit()

    # Créer une source de contrôle de tension
    v_source = VoltageSourceDC(1, None, None, dc_voltage=5.0)
    circuit.add_dipole(v_source)

    # Créer une CCCS contrôlée par notre source
    cccs = CurrentControlledCurrentSource(2, None, None)
    cccs.control_dipole_id = v_source.id
    cccs.gain = 3.0

    # Mettre à jour avec un vecteur d'état simulant 2A passant par la source de tension
    voltage_source_indices = {v_source.id: 0}
    state_vector = [2.0]

    val = MatrixStamper.update_dependent_source_current(
        cccs,
        circuit,
        None,
        None,
        None,
        state_vector,
        voltage_source_indices
    )

    # I_control = -2A, Gain = 3.0 -> I_cccs = -6.0 A
    assert val == -6.0


def test_voltage_source_edit_dialog_no_crash(qapp):
    """Vérifie que la boîte de dialogue Edit Value pour VoltageSource ne crashe pas et commute bien les états."""
    from PyQt5.QtWidgets import QDialog, QToolButton, QDoubleSpinBox
    from model.components import VoltageSource
    from view.main_window.main_window import MainWindow

    win = MainWindow()
    vs = VoltageSource(1, None, None, dc_voltage=5.0, amplitude=10.0, frequency=50.0)

    # Simuler l'acceptation du dialogue en changeant l'état vers AC
    def custom_exec(dlg):
        buttons = dlg.findChildren(QToolButton)
        assert len(buttons) >= 2
        # Bouton 0 = DC, Bouton 1 = AC
        spinboxes = dlg.findChildren(QDoubleSpinBox)
        # DC spinbox visible, AC spinboxes masquées
        dc_spin = spinboxes[0]
        amp_spin = spinboxes[1]
        assert not dc_spin.isHidden()
        assert amp_spin.isHidden()

        # Commuter vers AC
        buttons[1].setChecked(True)
        assert dc_spin.isHidden()
        assert not amp_spin.isHidden()

        # Modifier l'amplitude
        amp_spin.setValue(12.5)
        return QDialog.Accepted

    original_exec = QDialog.exec_
    try:
        QDialog.exec_ = custom_exec
        result = win._edit_source_parameters(vs)
        assert result is True
        assert vs.get_state() == "ac"
        assert vs.amplitude == 12.5
    finally:
        QDialog.exec_ = original_exec


def test_voltage_source_edit_dialog_cancel_restores_state(qapp):
    """Vérifie que l'annulation du dialogue restaure l'état d'origine du composant."""
    from PyQt5.QtWidgets import QDialog, QToolButton
    from model.components import VoltageSource
    from view.main_window.main_window import MainWindow

    win = MainWindow()
    vs = VoltageSource(1, None, None, dc_voltage=5.0)
    assert vs.get_state() == "dc"

    def custom_exec(dlg):
        buttons = dlg.findChildren(QToolButton)
        buttons[1].setChecked(True)  # Passe temporairement en AC
        return QDialog.Rejected

    original_exec = QDialog.exec_
    try:
        QDialog.exec_ = custom_exec
        result = win._edit_source_parameters(vs)
        assert result is False
        assert vs.get_state() == "dc"
    finally:
        QDialog.exec_ = original_exec


def test_current_source_edit_dialog_no_crash(qapp):
    """Vérifie que la boîte de dialogue Edit Value pour CurrentSource fonctionne également sans crash."""
    from PyQt5.QtWidgets import QDialog, QToolButton, QDoubleSpinBox
    from model.components import CurrentSource
    from view.main_window.main_window import MainWindow

    win = MainWindow()
    cs = CurrentSource(1, None, None, dc_current=1.0)

    def custom_exec(dlg):
        buttons = dlg.findChildren(QToolButton)
        buttons[1].setChecked(True)  # AC
        spinboxes = dlg.findChildren(QDoubleSpinBox)
        spinboxes[1].setValue(3.14)
        return QDialog.Accepted

    original_exec = QDialog.exec_
    try:
        QDialog.exec_ = custom_exec
        result = win._edit_source_parameters(cs)
        assert result is True
        assert cs.get_state() == "ac"
        assert cs.amplitude == 3.14
    finally:
        QDialog.exec_ = original_exec


def test_component_dialogs_state_translation_and_case(qapp):
    """Vérifie que EditStateDialog et EditValueDialog traduisent les états et gèrent la casse."""
    from model.components import VoltageSource
    from view.dialogs.component_dialogs import EditStateDialog, EditValueDialog

    vs = VoltageSource(1, None, None, state="DC")
    dlg_state = EditStateDialog(vs)
    assert dlg_state.state_input.count() == 2
    assert dlg_state.state_input.currentText() in ("DC", "source_state_dc")
    assert dlg_state.get_selected_state() == "dc"

    dlg_val = EditValueDialog(vs, current_value=5.0, unit="V")
    assert dlg_val.state_input is not None
    assert dlg_val.state_input.count() == 2
    assert dlg_val.get_state() == "dc"

