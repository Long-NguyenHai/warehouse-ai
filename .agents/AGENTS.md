# WarehouseMind — Agent Instructions

This is a **production-grade AI Warehouse Operating System** built with Python 3.14, NVIDIA Isaac Sim 6.0, and multi-provider LLM backends.

**Project:** WarehouseMind
**Language:** Python 3.14
**Simulator:** Isaac Sim 6.0
**LLM:** OpenAI / Gemini / Ollama (Strategy Pattern)

## Core Principles

1. **Clean Architecture** — Separate AI from simulation, business logic from infrastructure
2. **SOLID** — Single responsibility, dependency injection, interface segregation
3. **Test-Driven** — Write tests before implementation, target 80%+ coverage
4. **Security-First** — Validate inputs, protect API keys, safe defaults
5. **Immutability** — Use `@dataclass(frozen=True)`, never mutate existing objects
6. **Plan Before Execute** — Complex features require sprint planning

## Architecture Rules

- **AI ↔ Simulation separation**: Agents never call Isaac Sim APIs directly
- **Isaac Bridge pattern**: All Isaac Sim access goes through `isaac/bridge.py`
- **LLM abstraction**: All LLM calls go through `BaseLLM` — never import provider SDKs directly
- **Planner only plans**: `agents/planner.py` generates task lists, never sends robot commands
- **Event-driven communication**: Use `EventBus`, `MessageQueue`, `TaskQueue` from `agents/communication.py`

## Available Agents

| Agent | Purpose | When to Use |
|-------|---------|-------------|
| planner | Implementation planning | Complex features, multi-sprint work |
| architect | System design | Architectural decisions, new modules |
| tdd-guide | Test-driven development | New features, bug fixes |
| code-reviewer | Code quality | After writing/modifying code |
| python-reviewer | Python-specific review | Python code quality |
| fastapi-reviewer | FastAPI review | API endpoint design |
| security-reviewer | Vulnerability detection | API keys, input handling |
| performance-optimizer | Performance tuning | A* pathfinding, LLM calls |

## Coding Style

### Python Conventions

- **Type hints**: Required on all function signatures (`def plan(self, payload: PlannerInput) -> PlannerOutput:`)
- **Dataclasses**: Use `@dataclass(frozen=True)` for all data transfer objects
- **Imports**: stdlib → third-party → local, separated by blank lines
- **File size**: 200-400 lines typical, 800 max
- **Functions**: < 50 lines each
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes

### Error Handling

- Catch specific exceptions, never bare `except:`
- Use exception chaining (`raise X from e`)
- Custom exception hierarchy under `AppError`
- Fallback plans when LLM calls fail

## Testing Requirements

**Minimum coverage: 80%**

Test types (all required):
1. **Unit tests** — Individual agents, LLM providers, navigation algorithms
2. **Integration tests** — Planner + LLM, SceneBuilder + Spec
3. **E2E tests** — Full pipeline from order to task plan

**TDD workflow (mandatory):**
1. Write test first (RED) — test should FAIL
2. Write minimal implementation (GREEN) — test should PASS
3. Refactor (IMPROVE) — verify coverage 80%+

## Git Workflow

**Commit format:** `<type>: <description>` — Types: feat, fix, refactor, docs, test, chore, perf

## Project Structure

```
warehouse-ai/
├── agents/          — AI agents (planner, navigation, supervisor, communication)
├── backend/         — LLM providers (OpenAI, Gemini, Ollama)
├── config/          — Settings and environment configuration
├── isaac/           — Isaac Sim bridge layer (scene builder, physics, robots)
├── prompts/         — LLM prompt templates
├── scenes/          — Scene specifications
├── utils/           — Shared utilities
├── tests/           — Test suite (to be created)
├── docs/            — Architecture documentation
└── .agents/         — ECC skills and agent definitions
```

## Security Guidelines

- **NEVER** hardcode API keys (OpenAI, Gemini) in source code
- Use `.env` files with `python-dotenv`
- Validate all scene JSON input before processing
- Sanitize LLM responses before parsing as JSON
- Rate limit LLM calls in production
