# 3D workflow core — TDD evidence

## Source plan

Implementation scope was derived from `../implementation_plan.md`, limited to
the shared simulation core and Isaac Sim 3D scripts. Dashboard UI work was
explicitly deferred.

## User journeys

- As an operator, I can observe one robot complete all seven fulfillment steps
  in the required order.
- As an Isaac Sim adapter, I can consume a physics-independent workflow state
  and move a robot prim to its current position.
- As a dashboard process, I can safely read a complete JSON snapshot while the
  simulator is updating it.
- As a developer, I can validate the warehouse scene without installing Isaac
  Sim.

## RED and GREEN evidence

| Behavior | RED evidence | GREEN evidence |
|---|---|---|
| Seven ordered phases and kinematic movement | `ModuleNotFoundError: simulator.robot_workflow` | Four workflow tests pass |
| Atomic shared JSON schema | `ModuleNotFoundError: simulator.shared_state` | Three shared-state tests pass |
| Validated room configuration | `ModuleNotFoundError: simulator.scene_config` | Two scene-config tests pass |

Validation command:

```powershell
python -m unittest discover -s tests -v
```

Result: **9 tests passed** in 0.029 seconds.

Additional verification:

```powershell
python -m compileall -q simulator isaac_scripts tests
```

Result: all modules compiled. A full engine cycle was also serialized and read
back as `idle True 1.0`.

## Guarantees and known gaps

The tests guarantee phase ordering, cycle completion, movement clamping,
configuration validation, missing/invalid state handling, and JSON round-trip
behavior. Isaac Sim itself is not installed in the current environment, so USD
stage rendering and Carter asset loading require manual verification inside
Isaac Sim. Line coverage was not measured because the repository does not
currently include the `coverage` package; no dependency was added solely for
reporting.
