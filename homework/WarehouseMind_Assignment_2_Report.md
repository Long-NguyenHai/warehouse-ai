# Homework Assignment 2 — Dashboards, Alerts, and Decision-Making in Digital Twins

## WarehouseMind — Alerts & Decision-Support System

**Student:** Nguyen Hai Long - 1010056  
**Date:** August 2, 2026  
**Platform:** Python + Streamlit + Plotly + Custom Simulation Engine  

---

## 1. Scenario Overview

The **WarehouseMind Digital Twin** monitors the real-time operational status, progress, and physical battery health of an autonomous mobile robot (AMR) performing warehouse order fulfillment tasks. The digital twin tracks four primary telemetry variables:

1.  **`Battery_Level` (Mức pin - %):** Measures the remaining electrical capacity of the robot. This variable is crucial for preventing the robot from shutting down in active traffic lanes.
2.  **`Phase_Progress` (Tiến trình tác vụ - %):** Measures how far along the robot is in its current workflow phase (e.g., traveling to storage shelves or packing stations).
3.  **`Cycle_Time` (Thời gian chu kỳ - giây):** Tracks the total elapsed time of the active fulfillment cycle, helping operators measure throughput and identify latency.
4.  **`Health_Index` (Chỉ số sức khỏe - 0-100):** Measures the overall operational health index and risk status of the AMR. The score starts at 100 (Perfect) and dynamically degrades based on warning alerts (-30) and critical battery levels (-50).

The simulation advances the robot through a 7-step fulfillment workflow: **Receive Order → Confirm Item → Find Location → Pick → Pack → Label → Move to Shipping**.

---

## 2. Application Use Case

In high-throughput logistics warehouses, unplanned robot downtime can paralyze sorting lanes and cause cascading delays. This digital twin supports two critical operational use cases:

*   **Preventing Middle-of-Workflow Depletion:** By monitoring `Battery_Level`, the twin alerts warehouse managers before a robot depletes its power mid-lane, allowing the system to preemptively reroute it.
*   **Stuck/Deadlock Detection:** If a robot encounters an unexpected obstacle (e.g., fallen boxes or human traffic) and remains in the `Find Location` path planning phase for too long, the system triggers a warning so operators can inspect the floor or initiate rerouting.

---

## 3. Thresholds & Alert Rules

To translate raw telemetry into actionable operational insights, the digital twin application layer implements a rule-based alerting engine with two primary rules:

### Rule 1: Emergency Charging Alert (Critical - Red)
*   **Threshold:** `Battery_Level < 15%`
*   **Severity:** **Critical (Đỏ)**
*   **Trigger:** Triggered when the robot's battery drops below 15%. This level represents the minimum energy required to safely return to the Receiving zone without completely draining.

### Rule 2: Path Stuck Alert (Warning - Yellow)
*   **Threshold:** `Robot Phase == Find Location` and duration in this phase `> 5.0 seconds`.
*   **Severity:** **Warning (Vàng)**
*   **Trigger:** Under normal conditions, the path planning step takes less than 1.0 second. If the robot remains stuck in `Find Location` for more than 5.0 seconds, it indicates a pathfinding failure or physical deadlock.

---

## 4. Decision Logic & Feedback Loop

The digital twin includes automated feedback loops to mitigate risks without requiring immediate operator action.

### 4.1. Automatic Rerouting (Decision Logic)
When **Rule 1** is violated (`Battery_Level < 15.0%`), the decision layer intercepts the robot's state machine and forces the phase from its active task to `RETURN_TO_CHARGING`.
*   **Target Position Override:** The target coordinates are overridden to the charging dock position `(3.0, 2.0, 0.0)` in the Receiving zone.
*   **Workflow Interruption:** The robot immediately halts its current order and begins traveling to the charging zone.

### 4.2. Safety Shutdown Loop (Bonus Feature)
To protect lithium-ion batteries from deep discharge damage, a secondary feedback loop is implemented:
*   **Trigger:** If `Battery_Level < 10.0%`
*   **Action:** The simulation engine triggers a **Safety Shutdown/Pause** (`playing = False`) to preserve remaining power.
*   **Visualization feedback:** The robot's avatar on the 2D Floor Plan and 3D Room visualization instantly changes color from Blue to **Red** (`#ef4444`) to visually stand out on the dashboard.

---

## 5. Dashboard Implementation & Wireframe Description

The dashboard is built using **Python and Streamlit** to provide a real-time monitoring interface for operators.

### 5.1. Dashboard Layout & Components
1.  **Top Title Header:** Custom CSS styling displaying `"WarehouseMind — 2D / 3D Robot Workflow Monitor"`.
2.  **Active Alerts Banner:** Dynamically displays warning banners at the top of the screen:
    *   `st.warning(...)` for Rule 2 (Yellow) stuck warnings.
    *   `st.error(...)` for Rule 1 (Red) critical battery levels.
3.  **Metrics Row (6 Cards):** Displays real-time KPI variables:
    *   **Phase:** Current robot state (e.g., Return to Charging Station, Find Location).
    *   **Phase Progress:** % progress in the current phase.
    *   **Total Progress:** Cumulative workflow progress.
    *   **Battery Level:** Real-time state of charge.
    *   **Health Index:** Real-time health status indicator (colored green, yellow, or red dynamically).
    *   **Cycle Time:** Elapsed time in seconds.
4.  **Split Visualization View:**
    *   **Left (2D Floor Plan):** A bird's-eye Plotly chart displaying zones, shelves, stations, robot path trail, and charging docks. The robot dot turns Orange below 15% and Red below 10%.
    *   **Right (3D Warehouse Room):** A 3D scatter/mesh plot illustrating the robot moving through the physical room in real-time.
5.  **Bottom Panel:**
    *   **Workflow Panel:** A step-by-step progress checklist tracking the 7 fulfillment steps.
    *   **Event Timeline:** Logs key events like phase changes and workflow completions.
    *   **Alert History Log:** A persistent logger showing time-stamped alerts to prove historical audit trails.
6.  **Interactive Sidebar:**
    *   Includes a **Simulate Battery Level (%)** slider to drag battery down manually to test threshold behaviors.
    *   Includes a **Force stuck in Find Location** toggle to test deadlock alerts.

---

## 6. Screenshots of the Working Dashboard

### Screenshot 1: Normal Operation (No Alerts)
*(The robot is moving along its trail, battery is healthy, metrics are blue, health index is 100/100, and no warnings are active.)*

### Screenshot 2: Stuck Warning (Rule 2 Active)
*(The "Force stuck in Find Location" toggle is ON. The robot is stuck at `Find Location` for > 5s. A yellow warning banner is displayed at the top, and Health Index degrades to 70/100.)*

### Screenshot 3: Critical Battery & Automatic Reroute (Rule 1 Active)
*(The battery is set to 14.0%. A red critical alert banner is displayed at the top. The robot's phase is forced to `Return To Charging Station`, its target changes to the charging dock, and Health Index degrades to 50/100.)*

### Screenshot 4: Safety Shutdown (Bonus Feedback Loop Active)
*(The battery is set to 9.0%. The simulation is automatically paused. The robot turns bright red on both the 2D Map and 3D Room, and Health Index drops to 5/100.)*

---

## 7. Reflection, Usability & Limitations

### 7.1. Usability Insights
The implementation of synchronized 2D/3D maps combined with real-time alert banners significantly reduces the cognitive load on warehouse operators. Visual warnings (yellow and red) immediately draw attention to the specific robot in distress, while the automatically triggered charging redirection (decision feedback loop) prevents traffic blockages before they happen. The addition of a dynamic Health Index scoring system provides clear metrics for warehouse maintenance teams.

### 7.2. System Limitations
*   **Lack of Physics Collision in Standalone Mode:** Since the simulation runs in a web browser without Isaac Sim, it relies on mathematical distance ticks rather than actual wheel traction and physical collision bounds.
*   **Simple Battery Model:** The current battery drain model is deterministic based on speed and distance. In a real-world scenario, factors like payload weight, floor incline, and battery health degradation would introduce non-linear drain curves.
*   **One-Way Control (Simulated):** The feedback loop changes the simulated state, but does not send control packets back to a physical robot actuator.

### 7.3. Future Improvements
*   **Integration with Real Sensors:** Integrating MQTT or WebSockets to feed real telemetry from actual AMRs.
*   **Machine Learning Triggers:** Utilizing predictive maintenance algorithms to forecast battery degradation and motor failure based on historical cycle times and vibration logs.
