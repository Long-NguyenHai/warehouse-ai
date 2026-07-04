# WarehouseMind Architecture

## Sprint 1: AI Engine

- `backend/llm.py` defines `BaseLLM` and the strategy implementations for OpenAI, Gemini, and Ollama.
- The rest of the system talks only to `BaseLLM`; provider selection is centralized in `create_llm()`.
- `agents/planner.py` consumes the abstract LLM and produces structured task plans.

## Sprint 2: Isaac Bridge

- `isaac/bridge.py` is the single facade exposed to the application.
- `isaac/scene_builder.py` accepts JSON only and converts it into a validated scene specification.
- `isaac/runtime.py` is the only place that attempts Isaac Sim imports.
- `asset_manager.py`, `robot_spawner.py`, `physics_manager.py`, `camera_manager.py`, and `lighting_manager.py` split responsibilities so each concern is independently testable.

## Dependency Flow

```mermaid
graph TD
    main.py --> config.settings
    main.py --> backend.llm
    main.py --> agents.planner
    isaac.bridge --> isaac.scene_builder
    isaac.scene_builder --> isaac.spec
    isaac.scene_builder --> isaac.asset_manager
    isaac.scene_builder --> isaac.robot_spawner
    isaac.scene_builder --> isaac.physics_manager
    isaac.scene_builder --> isaac.camera_manager
    isaac.scene_builder --> isaac.lighting_manager
    isaac.asset_manager --> isaac.runtime
    isaac.robot_spawner --> isaac.runtime
    isaac.physics_manager --> isaac.runtime
    isaac.camera_manager --> isaac.runtime
    isaac.lighting_manager --> isaac.runtime
```

## Why This Shape

- AI is isolated from simulation so future robot or dashboard work can evolve without tangling concerns.
- The bridge isolates Isaac-specific code so migration to real hardware later only touches adapter modules.
- The planner returns structured task objects so orchestration layers do not depend on raw text prompts.

## Roadmap

- Add navigation, vision, analytics, and supervisor agents as separate application services.
- Add PostgreSQL/SQLite repositories behind clean interfaces.
- Add FastAPI endpoints and a dashboard API that consumes planner and analytics outputs.
- Add ROS2 and real-robot adapters behind the same bridge pattern used for Isaac Sim.