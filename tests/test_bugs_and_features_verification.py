"""
Tests de vérification des 7 points de BUGS_AND_FEATURES.md :
1. BJT NPN/PNP dans Edit Value
2. MOSFET Canal N/P dans Edit Value + rendu + solveur PMOS
3. OpAmp 3/5 nœuds dans Edit Value + gestion des nœuds
4. Composants > 2 nœuds (toolbar, snap fils, partage fils, potentiomètre, copier-coller, suppression)
5. Noms des états en-dehors et en-dessous des rectangles de dessin dans Edit Value
6. Mesure voltmètre / ampèremètre épurée + modes d'affichage
7. Flèche de tension masquée par défaut sur les instruments + option pour la réactiver
"""

from __future__ import annotations

import pytest
from PyQt5.QtGui import QPainter, QPixmap
from PyQt5.QtWidgets import QApplication, QDialog, QLabel, QStyleOptionGraphicsItem, QToolButton

from model.circuit import Circuit
from model.components import (
    Ammeter,
    Diode,
    MOSFET,
    MOSFET_PMOS,
    OpAmp,
    Potentiometer,
    Resistor,
    Transformer,
    Transistor,
    VoltageSourceDC,
    Voltmeter,
)
from solver.dc_solver import DCSolver
from view.component_item import create_component_item
from view.main_window.main_window import MainWindow
from view.wire_item import WireItem


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_bjt_mosfet_opamp_edit_value_and_toolbar_enabled(qapp):
    """Points 1, 2, 3 : Edit Value actif et fonctionnel pour BJT, MOSFET et OpAmp."""
    circuit = Circuit()
    win = MainWindow(model=circuit)
    win.scene.add_component_at("transistor", 0.0, 0.0)
    win.scene.add_component_at("mosfet", 100.0, 0.0)
    win.scene.add_component_at("opamp", 200.0, 0.0)

    items_by_type = {type(it.component): it for it in win.scene.items() if hasattr(it, "component")}
    for cls in (Transistor, MOSFET, OpAmp):
        it = items_by_type[cls]
        win.scene.clearSelection()
        it.setSelected(True)
        win._update_transform_actions_visibility()
        assert win.toolbar_edit_value_action.isVisible()
        assert win.toolbar_edit_value_action.isEnabled()

    original_exec = QDialog.exec_
    try:
        # BJT NPN -> PNP
        win.scene.clearSelection()
        items_by_type[Transistor].setSelected(True)
        QDialog.exec_ = lambda dlg: (dlg.findChildren(QToolButton)[1].setChecked(True), QDialog.Accepted)[1]
        win.on_edit_value()
        assert items_by_type[Transistor].component.get_state() == "PNP"

        # MOSFET NMOS -> PMOS
        win.scene.clearSelection()
        items_by_type[MOSFET].setSelected(True)
        QDialog.exec_ = lambda dlg: (dlg.findChildren(QToolButton)[1].setChecked(True), QDialog.Accepted)[1]
        win.on_edit_value()
        assert items_by_type[MOSFET].component.get_state() == "PMOS"

        # OpAmp 3 -> 5 -> 3 bornes
        win.scene.clearSelection()
        op_item = items_by_type[OpAmp]
        op_item.setSelected(True)
        QDialog.exec_ = lambda dlg: (dlg.findChildren(QToolButton)[1].setChecked(True), QDialog.Accepted)[1]
        win.on_edit_value()
        assert op_item.component.get_state() == "opamp_state_5"
        assert len(op_item.component.nodes) == 5

        nodes_before = len(circuit.nodes)
        win.scene.clearSelection()
        op_item.setSelected(True)
        QDialog.exec_ = lambda dlg: (dlg.findChildren(QToolButton)[0].setChecked(True), QDialog.Accepted)[1]
        win.on_edit_value()
        assert op_item.component.get_state() == "opamp_state_3"
        assert len(op_item.component.nodes) == 3
        assert len(circuit.nodes) == nodes_before - 2
    finally:
        QDialog.exec_ = original_exec
        win.close()


def test_mosfet_pmos_dc_behavior():
    """Point 2 : vérifie le bon fonctionnement DC du MOSFET PMOS (bloqué et passant)."""
    c_off = Circuit()
    n_vdd = c_off.create_node(0, 0)
    n_gnd = c_off.create_node(10, 0, is_ground=True)
    n_d = c_off.create_node(20, 0)
    c_off.add_dipole(VoltageSourceDC(1, n_vdd, n_gnd, dc_voltage=5.0))
    c_off.add_dipole(MOSFET_PMOS(2, n_d, n_vdd, n_vdd))
    c_off.add_dipole(Resistor(3, n_d, n_gnd, resistance=1000.0))
    DCSolver().solve(c_off)
    assert n_d.potential < 0.01

    c_on = Circuit()
    n_vdd = c_on.create_node(0, 0)
    n_gnd = c_on.create_node(10, 0, is_ground=True)
    n_d = c_on.create_node(20, 0)
    c_on.add_dipole(VoltageSourceDC(1, n_vdd, n_gnd, dc_voltage=5.0))
    c_on.add_dipole(MOSFET_PMOS(2, n_d, n_gnd, n_vdd))
    c_on.add_dipole(Resistor(3, n_d, n_gnd, resistance=1000.0))
    DCSolver().solve(c_on)
    assert n_d.potential > 4.0


def test_multiterminal_wire_snap_sharing_potentiometer_copy_delete(qapp):
    """Point 4 : gestion complète des composants à > 2 nœuds."""
    circuit = Circuit()
    win = MainWindow(model=circuit)
    scene = win.scene

    scene.add_component_at("transistor", 0.0, 0.0)
    scene.add_component_at("transformer", 200.0, 0.0)
    assert len(circuit.nodes) == 7

    # Snap fil sur 3e borne (émetteur à (15, 25))
    snapped = scene.get_wire_snap_position(None, 16.0, 26.0, threshold=15.0)
    assert snapped.x() == pytest.approx(15.0)
    assert snapped.y() == pytest.approx(25.0)

    # Copier-coller + suppression sans nœuds orphelins
    for it in scene.items():
        if hasattr(it, "component"):
            it.setSelected(True)
    assert scene.copy_selection() is True
    assert scene.paste_selection() is True
    assert len(circuit.dipoles) == 4
    assert len(circuit.nodes) == 14

    for it in scene.items():
        if hasattr(it, "component"):
            it.setSelected(True)
    scene.delete_selection()
    assert len(circuit.dipoles) == 0
    assert len(circuit.nodes) == 0

    # Partage de fil sur borne >=3 et réattachement curseur potentiomètre
    n_a = circuit.create_node(-30.0, 0.0)
    n_w = circuit.create_node(0.0, -20.0)
    n_b = circuit.create_node(30.0, 0.0)
    pot = Potentiometer(10, n_a, n_w, n_b)
    circuit.add_dipole(pot)
    wire = circuit.create_wire(n_w, n_b)
    w_item = WireItem(wire)
    assert w_item._node_shared_with_dipole(n_w, circuit) is True

    n_target = circuit.create_node(0.0, -40.0)
    scene._reattach_component_terminal_node(pot, 1, n_target)
    assert pot.node_b is n_b
    assert pot.node_w.position == n_target.position
    win.close()


def test_state_selector_labels_outside_button_rectangles(qapp):
    """Point 5 : noms des états en-dehors et en-dessous des rectangles de dessin."""
    from utils.translator import Translator

    Translator.load_language("fr")
    win = MainWindow(model=Circuit())
    diode = Diode(1, None, None)
    container, _ = win._create_state_selector_widget(diode, diode.get_state_options(), "standard")

    buttons = container.findChildren(QToolButton)
    labels = container.findChildren(QLabel)
    assert len(buttons) == 3
    assert len(labels) == 3
    for btn in buttons:
        assert btn.text() == ""
    assert [lbl.text() for lbl in labels] == ["Standard", "Zener", "LED"]
    win.close()


def test_instruments_readout_and_voltage_arrow_option(qapp):
    """Points 6 et 7 : rendu voltmètre/ampèremètre et flèche de tension désactivée par défaut."""
    circuit = Circuit()
    win = MainWindow(model=circuit)

    action = win.custom_actions["action_show_instrument_voltage_arrows"]
    assert action.isCheckable()
    assert not action.isChecked()
    assert win.scene.show_instrument_voltage_arrows is False

    win.on_toggle_instrument_voltage_arrows()
    assert win.scene.show_instrument_voltage_arrows is True
    assert action.isChecked() is True

    win.on_toggle_instrument_voltage_arrows()
    assert win.scene.show_instrument_voltage_arrows is False
    assert action.isChecked() is False

    n1 = circuit.create_node(0, 0)
    n2 = circuit.create_node(60, 0)
    vm_item = create_component_item(Voltmeter(1, n1, n2))
    am_item = create_component_item(Ammeter(2, n1, n2))
    win.scene.addItem(vm_item)
    win.scene.addItem(am_item)

    pixmap = QPixmap(120, 120)
    painter = QPainter(pixmap)
    opt = QStyleOptionGraphicsItem()
    vm_item.paint(painter, opt)
    am_item.paint(painter, opt)
    painter.end()

    # Par défaut en mode "hover", et basculable vers "always"
    assert win.scene.meter_label_mode == "hover"
    assert win.custom_actions["meter_label_hover"].isChecked() is True
    assert vm_item.acceptHoverEvents() is True
    assert am_item.acceptHoverEvents() is True
    win.set_meter_label_mode("always")
    assert win.scene.meter_label_mode == "always"

    # Le bouton Edit Value doit être masqué pour les composants non modifiables (Ground, Voltmeter, Ammeter)
    win.scene.clearSelection()
    vm_item.setSelected(True)
    win._update_transform_actions_visibility()
    assert win.toolbar_edit_value_action.isVisible() is False
    assert win.custom_actions["action_edit_value"].isVisible() is False

    # Les icônes d'état d'un OpAmp doivent avoir la grande taille (72x60)
    op = OpAmp(10, None, None, None)
    container, _ = win._create_state_selector_widget(op, op.get_state_options(), "opamp_state_3")
    for btn in container.findChildren(QToolButton):
        assert btn.iconSize().width() >= 72
        assert btn.iconSize().height() >= 60

    win.close()
