# Homework Assignment 1 — Part A: Comparative Analysis

## AnyLogic PLE vs Custom Python/Streamlit Digital Twin Stack

**Student:** Nguyen Hai Long - 1010056  
**Date:** July 5, 2026

---

## 1. Introduction

This report compares two practical digital-twin options for a warehouse workflow prototype: **AnyLogic Personal Learning Edition (PLE)** and a **custom Python/Streamlit digital twin stack**. The comparison is anchored on the current project, **WarehouseMind**, which now runs as a standalone browser-based workflow twin with simulated inputs, 2D/3D visual representation, and decision output.

AnyLogic PLE is a mature off-the-shelf simulation platform used widely in operations research, logistics, and supply-chain modeling. The Python/Streamlit stack is a code-first, lightweight stack built from open-source components such as Python, Streamlit, Plotly, and a custom workflow engine. It is not a commercial platform, but it is a realistic option for project-specific digital twins where the UI, data flow, and state machine must be tailored to one workflow.

---

## 2. Comparison Table

| Criteria | AnyLogic PLE | Custom Python/Streamlit Digital Twin Stack |
|---|---|---|
| **Target Industry** | Logistics, supply chain, healthcare, manufacturing, pedestrian and traffic simulation | Project-specific warehouse workflows, rapid prototyping, internal dashboards, education |
| **Simulation Capabilities** | Hybrid simulation: agent-based, discrete-event, and system dynamics in one environment | Code-driven simulation with custom state machines, event loops, simulated telemetry, and time-based UI updates |
| **Modeling Language or Tools** | Visual drag-and-drop model editor, Java for custom logic, GIS and database integrations | Python modules, Streamlit UI, Plotly charts, custom dataclasses, JSON/CSV data exchange |
| **Integration with IoT/Cloud** | REST connectors, database connectors, cloud publishing via AnyLogic Cloud, MQTT support | Easy integration with files, REST APIs, MQTT, WebSocket, and Python-based data pipelines; cloud support depends on what is coded |
| **Ease of Use** | Moderate learning curve; visual modeling is accessible, but advanced logic still requires learning the toolchain | Easy for Python users; no special modeling IDE, but more engineering work is needed to build UI, simulation, and persistence from scratch |
| **Openness / Cost** | Freemium desktop PLE for learning; professional and academic licenses available; closed-source product | Open-source stack built from Python ecosystem components; low cost, but requires developer effort and maintenance |
| **Community / Support** | Mature community, official documentation, tutorials, and many logistics examples | Large Python ecosystem and strong documentation for individual libraries, but no single integrated digital-twin community |

---

## 3. Detailed Analysis

### 3.1 Target Industry

**AnyLogic PLE** is designed for operations research and business process simulation. It is especially strong in logistics, supply-chain planning, queuing systems, and warehouse flow analysis. The platform is useful when the goal is to evaluate throughput, resource utilization, bottlenecks, and process timing.

The **Python/Streamlit stack** is more suitable for a project-specific digital twin. In the current WarehouseMind prototype, it models a warehouse workflow with a single robot, a fixed floor layout, and live UI feedback. This makes it ideal for a university prototype where the model must be shaped around one exact use case instead of a general modeling environment.

### 3.2 Simulation Capabilities

AnyLogic provides mature hybrid simulation features. A model can combine agent-based behavior, discrete-event process flow, and system dynamics inside one workspace. That is valuable when a warehouse model needs both macro-level throughput analysis and micro-level agent behavior.

The Python stack uses a custom workflow engine instead. In WarehouseMind, the robot advances through seven phases: receive order, confirm item, find location, pick, pack, label, and move to shipping. The engine updates progress, target position, phase completion, and cycle status in code. This approach is simpler and easier to adapt, but it does not provide the built-in breadth of AnyLogic.

### 3.3 Modeling Language or Tools

AnyLogic is visual first. Most warehouse models can be assembled by placing libraries on a canvas, configuring flows, and writing Java only for custom behavior.

The Python/Streamlit stack is code first. The current project uses Python dataclasses for the warehouse model, a workflow state machine for robot behavior, Plotly for 2D and 3D rendering, and Streamlit for the web dashboard. This gives full control over the UI and data structures, but the developer must implement more pieces manually.

### 3.4 Integration with IoT / Cloud

AnyLogic supports external data sources and cloud deployment, which is useful for cloud-hosted simulation and live operational data feeds.

The Python stack can integrate with IoT or cloud services just as well, but only through the components the developer adds. In practice, this makes the stack flexible rather than opinionated. For WarehouseMind, the project already uses JSON state exchange and can be extended to REST, MQTT, or database-backed pipelines later.

### 3.5 Ease of Use

AnyLogic is easier for non-programmers because it offers a graphical interface and built-in modeling abstractions. However, learning the full platform still takes time, especially if the model grows complex.

Python/Streamlit is easier for users already comfortable with Python. The learning curve is lower at the language level, but the developer is responsible for building the full experience: simulation logic, rendering, refresh control, and state synchronization. For a small academic prototype, that trade-off is often acceptable.

### 3.6 Openness / Cost

AnyLogic PLE is free for learning, but it is still a closed commercial platform with limits on model size and features. Professional use requires paid licensing.

The Python stack is built from open-source tools. Python, Streamlit, Plotly, and supporting libraries can be used with little or no licensing cost. The downside is that the project owns the integration burden, testing, and maintenance.

### 3.7 Community / Support

AnyLogic has a mature, domain-specific support ecosystem. There are official tutorials, documentation, and many logistics-focused examples.

Python has an enormous ecosystem, but support is distributed across many libraries. That is helpful for flexibility, but it means the developer must assemble a solution from multiple sources instead of relying on one integrated vendor platform.

---

## 4. Summary and Recommendation

| Aspect | Better Option |
|---|---|
| Fast warehouse process modeling with built-in libraries | **AnyLogic PLE** |
| Custom UI and project-specific behavior | **Python/Streamlit stack** |
| Low-cost academic prototype | **Python/Streamlit stack** |
| Mature simulation ecosystem | **AnyLogic PLE** |
| Easy extension for this WarehouseMind workflow demo | **Python/Streamlit stack** |

For this assignment and the current WarehouseMind project, the **Python/Streamlit digital twin stack** is the better fit because the prototype needs a custom 7-step workflow, a web dashboard, and synchronized 2D/3D views in one controlled environment. AnyLogic PLE is still the stronger general-purpose simulation platform, but the Python stack gives more direct control over the exact workflow logic and interface required for this project.

---

## References

1. AnyLogic Help — https://anylogic.help/
2. Streamlit Documentation — https://docs.streamlit.io/
3. Plotly Python Documentation — https://plotly.com/python/
4. Python Documentation — https://docs.python.org/
5. WarehouseMind project source code in this repository
