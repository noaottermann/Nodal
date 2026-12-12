# Nodal

### Electrical Circuit Simulator | Python · PyQt5 · NumPy

Nodal is a desktop application for designing, simulating and analyzing electrical circuits through an interactive graphical interface.

It provides three simulation modes — DC, AC and transient analysis — powered by a Modified Nodal Analysis (MNA) solver. The application combines electrical engineering concepts, numerical methods and modular software architecture in a single environment.

---

## Features

### Circuit Design

- Interactive graphical editor for building electrical circuits.
- Component placement, connection and configuration.
- Automatic node and connection management.
- Grid-based workspace with magnetic snapping.
- Component selection, movement, rotation and editing.
- Undo/Redo support.
- Predefined circuit examples.

### Supported Components

Nodal supports several types of electrical components, including:

| Category | Components |
|---|---|
| Passive components | Resistors, capacitors and inductors |
| Sources | Voltage and current sources |
| Non-linear components | Diodes |
| Multi-terminal components | Operational amplifiers, transistors and transformers |

Each component can be configured through its properties.

### Simulation Engines

Nodal provides three complementary simulation modes.

**DC Analysis — Direct Current**

- Computes the operating point of a circuit.
- Calculates node voltages and component currents.
- Supports non-linear components through iterative Newton-Raphson solving.

**AC Analysis — Alternating Current**

- Performs small-signal frequency-domain analysis.
- Uses complex phasors and component impedances.
- Supports frequency sweeps.
- Allows the analysis of frequency-dependent circuit behavior.

**Transient Analysis — Time Domain**

- Simulates circuit behavior over time.
- Supports capacitor and inductor dynamic models.
- Uses implicit numerical integration methods, including Backward Euler and Trapezoidal integration.
- Provides time-dependent voltage and current results.

### Results & Visualization

- Graphical visualization of simulation results.
- Voltage and current analysis.
- Time-domain waveforms.
- Frequency-domain analysis.
- Export of simulation data to CSV.

### Application Customization

- French and English interface.
- Customizable visual themes.
- Configurable keyboard shortcuts.
- Circuit import and export using JSON.

---

## Numerical Methods

### Modified Nodal Analysis (MNA)

The simulation engine is based on **Modified Nodal Analysis**, a widely used method for solving electrical circuits.

The circuit is translated into a system of linear equations:

\[
\mathbf{A}\mathbf{x}=\mathbf{z}
\]

Where:

- \(\mathbf{A}\) is the system matrix assembled from the circuit components.
- \(\mathbf{x}\) contains the unknown node voltages and additional branch currents.
- \(\mathbf{z}\) contains the known current and voltage contributions.

Each component contributes its own equations to the system through a polymorphic stamping mechanism.

This approach allows the solver to handle different component types while keeping the numerical engine modular and extensible.

### Simulation Techniques

| Analysis | Main numerical approach |
|---|---|
| DC | Modified Nodal Analysis and Newton-Raphson iterations |
| AC | Complex-valued MNA and frequency sweeps |
| Transient | Time integration using Backward Euler and Trapezoidal methods |

---

## Technologies

**Language**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)

**GUI Framework**

![PyQt5](https://img.shields.io/badge/PyQt5-41CD52?style=flat-square&logo=qt&logoColor=white)

**Scientific Computing**

![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=flat-square&logo=scipy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat-square&logo=python&logoColor=white)

**Testing & Code Quality**

![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![MyPy](https://img.shields.io/badge/MyPy-2A6DB2?style=flat-square&logo=python&logoColor=white)

---

## Installation

### Prerequisites

- Python 3.9 or later
- pip

### 1. Clone the repository

```bash
git clone https://github.com/noaottermann/Nodal.git
cd Nodal
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**

```bash
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install PyQt5 numpy scipy matplotlib
```

### 4. Launch the application

```bash
python main.py
```

The application will start with its splash screen before opening the main workspace.

---

## Getting Started

A typical workflow consists of the following steps:

1. **Create a circuit:** Add components from the component panel to the workspace.
2. **Connect components:** Place nodes and connect the components using wires.
3. **Configure parameters:** Set component values and other relevant properties.
4. **Choose a simulation mode:** Select DC, AC or transient analysis.
5. **Run the simulation:** Let the numerical solver calculate the circuit response.
6. **Analyze the results:** Explore the generated graphs and numerical data.
7. **Export your work:** Save the circuit or export simulation results.

---

## Architecture

Nodal follows a modular **Model-View-Controller (MVC)** architecture, separating electrical modeling, application logic, numerical solving and graphical presentation.

| Layer | Responsibility |
|---|---|
| `model/` | Electrical components, circuit topology, nodes and wires. |
| `view/` | PyQt5 graphical interface, canvas, dialogs and component panels. |
| `controller/` | Application logic, user interactions, editing and simulation orchestration. |
| `solver/` | DC, AC and transient simulation engines based on MNA. |
| `persistence/` | Circuit serialization, JSON import/export and CSV export. |
| `config/` | Application configuration and physical constants. |
| `utils/` | Shared utilities, localization and asset management. |
| `locales/` | French and English translations. |
| `tests/` | Unit and integration tests. |

### Design Patterns

Several software design patterns help keep the application modular and maintainable:

- **Model-View-Controller:** Separates the user interface, application logic and electrical model.
- **Strategy:** Allows different simulation approaches to share a common structure.
- **Polymorphic Stamping:** Lets components contribute their equations to the MNA system.
- **Command & Memento:** Supports editing history and Undo/Redo operations.
- **Observer:** Uses Qt signals and slots to synchronize application components.
- **Service Layer:** Separates file operations and persistence from the rest of the application.

For a more detailed explanation, see [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Project Structure

```text
Nodal/
├── main.py
├── requirements.txt
├── pyproject.toml
├── ARCHITECTURE.md
├── CONTRIBUTING.md
│
├── config/
├── model/
├── controller/
├── solver/
├── persistence/
├── utils/
├── view/
│   ├── canvas/
│   ├── main_window/
│   ├── dialogs/
│   └── components_panel.py
│
├── assets/
├── locales/
└── tests/
```

---

## Development & Testing

### Development Dependencies

Install the tools used for testing and static type checking:

```bash
pip install pytest pytest-cov mypy
```

### Run Tests

```bash
python -m pytest tests/
```

### Run Tests with Coverage

```bash
python -m pytest tests/ --cov=. --cov-report=term-missing
```

The test suite covers several parts of the application, including:

- Circuit models and electrical components.
- Circuit serialization and deserialization.
- Simulation engines.
- User interface components.
- Import and export operations.

For contribution guidelines and coding conventions, see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Documentation

- [Architecture Documentation](ARCHITECTURE.md) — Detailed explanation of the MVC architecture, MNA solver and design patterns.
- [Contributing Guide](CONTRIBUTING.md) — Development guidelines, testing and instructions for adding new components.
- [MIT License](LICENSE)

---

## Authors

**Noa Ottermann & Kaveh Khabir**

Developed as a project exploring electrical circuit simulation, numerical methods and desktop application development.

---

<p align="center">
  <i>Bringing electrical circuit simulation into an interactive environment.</i>
</p>
