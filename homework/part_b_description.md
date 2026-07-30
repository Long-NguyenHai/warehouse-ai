# Homework Assignment 1 — Part B: Prototype Description

## WarehouseMind — Standalone Warehouse Workflow Digital Twin

**Student:** Nguyen Hai Long - 1010056  
**Date:** July 5, 2026  
**Platform:** Python + Streamlit + Plotly + Custom Simulation Engine

---

## 1. System Overview

**WarehouseMind** is a standalone warehouse digital twin that simulates a single robot moving through a seven-step fulfillment workflow inside a virtual warehouse room. The project no longer depends on Isaac Sim for execution. Instead, the prototype runs entirely in the browser using a Python/Streamlit dashboard, Plotly-based 2D and 3D views, and a custom simulation engine.

The current prototype demonstrates the three core digital-twin pillars required by the assignment:

- **Real-time inputs**: simulated robot state, battery drain, workflow progression, and event messages
- **Virtual representation**: synchronized 2D floor plan and 3D room visualization
- **Decision output**: workflow panel, phase timeline, and runtime control buttons for simulation management

### Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                   VISUALIZATION LAYER                         │
│     Streamlit Dashboard (browser-based, real time)           │
│  ┌───────────────────┐  ┌─────────────────────────────────┐  │
│  │ 2D Floor Plan     │  │ 3D Warehouse Room               │  │
│  │ (zones, shelves,  │  │ (floor, walls, shelves, robot)  │  │
│  │  robot trail)      │  │                                 │  │
│  └───────────────────┘  └─────────────────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                    CONTROL / DECISION LAYER                  │
│  ┌───────────────────┐  ┌─────────────────────────────────┐  │
│  │ Workflow Panel    │  │ Event Timeline                  │  │
│  │ (7 phases,        │  │ (phase changes, reset, finish)  │  │
│  │ progress, battery) │  │                                 │  │
│  └───────────────────┘  └─────────────────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                      SIMULATION LAYER                        │
│  ┌───────────────────┐  ┌─────────────────────────────────┐  │
│  │ SimulationEngine   │  │ WarehouseSceneConfig            │  │
│  │ (7-step workflow)  │  │ (room, zones, shelves, robot)   │  │
│  └───────────────────┘  └─────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. Design Assumptions

### Warehouse Layout
- **Floor size:** 30m × 20m
- **Zones:** Receiving, Storage, Packing, Labeling, Shipping
- **Storage shelves:** 8 shelves in a 4×2 arrangement in the storage area
- **Robot:** one robot controlled by the simulation engine

### Workflow Assumptions
The robot runs a deterministic fulfillment cycle with the following steps:

1. Receive Order
2. Confirm Item
3. Find Location
4. Pick
5. Pack
6. Label
7. Move to Shipping

The robot state advances based on movement speed and phase duration. The prototype keeps the logic simple so the behavior is easy to understand and easy to present in class.

### Simulation Assumptions
- The robot is simulated in software only; there is no physical hardware connection
- Telemetry is generated from the engine rather than from real sensors
- The battery is modeled as a simple decreasing value during movement
- The current item location is mapped to one of the warehouse shelves in the storage area
- The visualization is intended for demonstration, not for physical collision-accurate robotics control

---

## 3. How the Prototype Works

The prototype has three main layers:

### 3.1 Simulation Engine
`SimulationEngine` advances a `WorkflowState` through the seven phases. Each tick updates:

- phase name
- robot position
- target position
- progress percentage
- phase progress
- completed phases
- cycle completion status

### 3.2 2D and 3D Visualization
- The **2D floor plan** shows the room outline, zones, shelves, robot marker, target marker, and motion trail
- The **3D room view** shows the same warehouse in a pseudo-3D representation with floor, walls, shelves, stations, robot, and target
- Both views are synchronized to the same workflow state

### 3.3 Dashboard Controls
The dashboard includes:

- auto play / loop workflow toggles
- refresh interval controls
- movement speed and phase duration sliders
- order and shelf selection controls
- restart, step once, and reset view actions

---

## 4. Digital Twin Pillars Demonstrated

| Pillar | Implementation |
|--------|----------------|
| **Real-time Inputs** | The simulation engine generates workflow updates, phase transitions, robot position, and battery drain in real time. |
| **Virtual Representation** | Streamlit renders a synchronized 2D floor plan and 3D room with the robot trail and target markers. |
| **Decision Output** | The workflow panel shows the current phase, progress, battery, and event timeline so the user can monitor or restart the simulation. |

---

## 5. What to Insert as Screenshots

Please insert your own screenshots from the running dashboard in the following places:

### Screenshot 1: Full Dashboard View
**Insert after this paragraph.**

Show the complete dashboard with the 2D map, 3D room, workflow panel, and event timeline visible at the same time.

### Screenshot 2: Robot Moving in the Room
**Insert after this paragraph.**

Show the robot at a mid-workflow phase, ideally while moving between zones so the trail and target marker are visible.

### Screenshot 3: Workflow Completion State
**Insert after this paragraph.**

Show the dashboard after the robot finishes the full seven-step cycle, with the event timeline showing the completion message.

### Screenshot 4: 2D and 3D Side-by-Side Views
**Insert after this paragraph.**

Show a close view of the 2D floor plan and the 3D room to demonstrate that both views remain synchronized.

---

## 6. Run Instructions

To run the prototype locally:

```powershell
cd warehouse-ai
python -m streamlit run dashboard/app.py
```

The dashboard opens in a web browser and refreshes automatically while the simulation runs.

---

## 7. Conclusion

WarehouseMind satisfies the assignment requirement for a small digital twin prototype because it includes:

- simulated real-time inputs
- a virtual warehouse representation
- decision output through workflow and timeline panels
- a self-contained runtime that runs in the browser

Compared with a heavier platform-based approach, this implementation is easier to customize for the exact workflow required by the project and is better aligned with the current standalone warehouse workflow demo.
