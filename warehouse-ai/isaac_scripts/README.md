# Isaac Sim PoC scripts

Run with Isaac Sim's Python interpreter from the project directory:

```powershell
python.bat isaac_scripts/run_workflow.py --save-usd runtime/warehouse_scene.usd
```

Use `--headless` for a non-visual run. The script writes
`runtime/robot_state.json` atomically on every step. The dashboard can consume
that file later without importing any Isaac Sim module.

The scene uses OpenUSD primitives for the room and resolves Carter from Isaac
Sim's configured asset root (`NVIDIA/Carter/carter_v1.usd`). No advanced
collision, grasping, or wheel physics is enabled in this PoC.
