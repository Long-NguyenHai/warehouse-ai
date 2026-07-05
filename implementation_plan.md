# PoC: Robot Fulfillment Workflow — 3D Simulation + 2D Dashboard

## Mục tiêu

Xây dựng **skeleton code** cho chu trình vận hành robot trong kho hàng:

```
Nhận đơn → Xác nhận hàng → Tìm vị trí → Pick → Pack → Label → Di chuyển đến Shipping
```

Gồm 2 thành phần lõi:
1. **3D Simulation** — Script USD/Python cho NVIDIA Isaac Sim mô phỏng toàn bộ chu trình trong 1 căn phòng
2. **2D Dashboard** — Streamlit dashboard giám sát từ xa, tracking tọa độ + trạng thái robot real-time

> [!IMPORTANT]
> Đây là **PoC** — bỏ qua vật lý phức tạp, xử lý va chạm nâng cao, giao diện đẹp mắt. Chỉ tập trung vào **khung sườn hoạt động được** và **kết nối data** giữa 3D ↔ 2D.

---

## Kiến trúc tổng thể

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Isaac Sim 3D Environment                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ Room USD │  │ Shelves  │  │ Robot    │  │ Workflow         │   │
│  │ (Floor,  │  │ (Cubes)  │  │ (Carter) │  │ State Machine    │   │
│  │  Walls)  │  │          │  │          │  │ (7 bước)         │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘   │
│                         │                                           │
│                    JSON File (shared state)                         │
├─────────────────────────────────────────────────────────────────────┤
│                    Shared Data Layer                                 │
│              robot_state.json (tọa độ, status, phase)               │
├─────────────────────────────────────────────────────────────────────┤
│                    Streamlit 2D Dashboard                           │
│  ┌──────────────────┐  ┌──────────────────────────────────────┐    │
│  │ Floor Plan 2D    │  │ Robot Status Panel                   │    │
│  │ (Room outline,   │  │ (Phase, Position, Battery,           │    │
│  │  Shelf positions,│  │  Current Task, Progress Bar)         │    │
│  │  Robot marker)   │  │                                      │    │
│  └──────────────────┘  └──────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

**Data flow**: Isaac Sim script ghi trạng thái robot ra file JSON → Dashboard đọc file JSON để hiển thị. Khi không chạy Isaac Sim, Dashboard sẽ tự chạy `SimulationEngine` nội bộ (fallback mode).

---

## Open Questions

> [!IMPORTANT]
> **Q1: Bạn đã cài Isaac Sim chưa?**
> Nếu chưa cài, phần 3D script sẽ là skeleton code chạy được khi mở trong Isaac Sim sau này. Dashboard 2D vẫn hoạt động độc lập nhờ fallback `SimulationEngine`.

> [!NOTE]
> **Q2: Số lượng robot?**
> Plan hiện tại mô phỏng **1 robot** chạy tuần tự 7 bước theo yêu cầu. Nếu cần nhiều hơn, cho tôi biết.

---

## Proposed Changes

### Component 1: Shared Data Layer (Simulator Core)

Tách biệt hoàn toàn logic mô phỏng ra khỏi cả Isaac Sim và Dashboard. Cả hai bên đều dùng chung data model này.

---

#### [NEW] [robot_workflow.py](file:///l:/warehouse-ai/warehouse-ai/simulator/robot_workflow.py)

**State machine cho 7 bước của robot:**

```python
class RobotPhase(Enum):
    RECEIVE_ORDER = "receive_order"       # 1. Nhận thông tin đơn hàng
    CONFIRM_ITEM = "confirm_item"         # 2. Xác nhận loại hàng hóa
    FIND_LOCATION = "find_location"       # 3. Tìm tọa độ/vị trí hàng
    PICK = "pick"                         # 4. Lấy hàng
    PACK = "pack"                         # 5. Đóng gói
    LABEL = "label"                       # 6. Dán nhãn
    MOVE_TO_SHIPPING = "move_to_shipping" # 7. Di chuyển đến shipping area
    IDLE = "idle"                         # Chờ đơn mới
```

- `@dataclass(frozen=True) WorkflowState`: snapshot của robot tại 1 thời điểm (phase, position, target_position, progress, order_info)
- `SimulationEngine`: class chạy state machine, mỗi `tick()` cập nhật phase + di chuyển robot dần về target position
- Định nghĩa `ZONE_POSITIONS` dict map mỗi phase → tọa độ mục tiêu trong phòng

---

#### [NEW] [shared_state.py](file:///l:/warehouse-ai/warehouse-ai/simulator/shared_state.py)

**Đọc/ghi trạng thái qua JSON file — cầu nối giữa Isaac Sim và Dashboard:**

```python
@dataclass(frozen=True)
class SharedRobotState:
    robot_id: str
    phase: str
    position: tuple[float, float, float]  # x, y, z
    target_position: tuple[float, float, float]
    order_id: str | None
    battery: float
    timestamp: float

def write_state(state: SharedRobotState, path: Path) -> None: ...
def read_state(path: Path) -> SharedRobotState | None: ...
```

---

#### [MODIFY] [warehouse_model.py](file:///l:/warehouse-ai/warehouse-ai/simulator/warehouse_model.py)

- Thêm `RobotPhase` field vào `RobotState` (thêm field `phase: str = "idle"`)
- Cập nhật `create_default()` — sửa layout phòng cho phù hợp: Receiving → Storage → Packing → Shipping (giữ nguyên 4 zones hiện tại, phù hợp rồi)

---

### Component 2: Isaac Sim 3D Simulation Scripts

Tạo thư mục `isaac_scripts/` chứa các file chạy **trực tiếp trong Isaac Sim**.

---

#### [NEW] `isaac_scripts/` directory

#### [NEW] [warehouse_room.py](file:///l:/warehouse-ai/warehouse-ai/isaac_scripts/warehouse_room.py)

**Script tạo môi trường 3D phòng kho:**
- Tạo sàn (ground plane) 30m × 20m
- Tạo 4 bức tường (cuboid prims)
- Tạo 4 zone markers (colored planes trên sàn)
- Tạo shelves giản lược (cubes) ở zone Storage
- Tạo packing station, labeling station (cube markers)
- Tạo shipping area (colored plane)

Dùng Isaac Sim Python API: `omni.isaac.core`, `omni.kit.commands`

---

#### [NEW] [spawn_robot.py](file:///l:/warehouse-ai/warehouse-ai/isaac_scripts/spawn_robot.py)

**Script spawn robot Carter vào scene:**
- Load robot USD asset từ Isaac Sim Nucleus (`/Isaac/Robots/Carter/`)
- Đặt tại vị trí ban đầu (Receiving zone)
- Cấu hình ArticulationController cơ bản (nếu có, nếu không thì chỉ dùng XformPrim để move)

---

#### [NEW] [run_workflow.py](file:///l:/warehouse-ai/warehouse-ai/isaac_scripts/run_workflow.py)

**Script chính chạy workflow simulation trong Isaac Sim:**
- Import `SimulationEngine` từ `simulator/robot_workflow.py`
- Mỗi physics step: gọi `engine.tick()` → cập nhật vị trí robot prim trong scene
- Ghi `SharedRobotState` ra file JSON sau mỗi step
- Chạy loop cho đến khi robot hoàn thành cycle (7 phases)

---

#### [NEW] [warehouse_scene.json](file:///l:/warehouse-ai/warehouse-ai/scenes/warehouse_scene.json)

**Scene configuration cho Isaac Sim:**
```json
{
  "floor": { "width": 30.0, "length": 20.0 },
  "zones": [
    { "id": "receiving", "bounds": [0, 0, 6, 20] },
    { "id": "storage", "bounds": [6, 0, 20, 20] },
    { "id": "packing", "bounds": [20, 0, 25, 20] },
    { "id": "shipping", "bounds": [25, 0, 30, 20] }
  ],
  "robot": {
    "type": "carter",
    "start_position": [3.0, 10.0, 0.0]
  }
}
```

---

### Component 3: 2D Dashboard (Sửa lại)

Viết lại dashboard tập trung vào **tracking robot workflow** thay vì hiển thị nhiều biểu đồ telemetry.

---

#### [MODIFY] [app.py](file:///l:/warehouse-ai/warehouse-ai/dashboard/app.py)

**Viết lại hoàn toàn** — Dashboard mới gồm 2 panel chính:

**Layout:**
```
┌──────────────────────────────────────────────────────┐
│  Header: WarehouseMind — Robot Workflow Monitor       │
├─────────────────────────────┬────────────────────────┤
│                             │  Robot Status Panel    │
│   Floor Plan 2D             │  ─────────────────     │
│   (Room outline, zones,     │  Phase: PICK           │
│    shelves, robot marker,   │  Position: (12.5, 7.2) │
│    path trail)              │  Order: ORD-001        │
│                             │  Battery: 85%          │
│                             │  Progress: ████░░ 57%  │
│                             │                        │
│                             │  Workflow Steps:       │
│                             │  ✅ Receive Order      │
│                             │  ✅ Confirm Item       │
│                             │  ✅ Find Location      │
│                             │  🔄 Pick               │
│                             │  ⬜ Pack               │
│                             │  ⬜ Label              │
│                             │  ⬜ Move to Shipping   │
├─────────────────────────────┴────────────────────────┤
│  Event Log (timeline of phase transitions)           │
└──────────────────────────────────────────────────────┘
```

**Logic:**
1. Kiểm tra file `robot_state.json` (từ Isaac Sim) → nếu có thì đọc data từ đó (**connected mode**)
2. Nếu không có file → chạy `SimulationEngine` nội bộ (**standalone mode**)
3. Auto-refresh mỗi 1 giây

---

#### [MODIFY] [warehouse_map.py](file:///l:/warehouse-ai/warehouse-ai/dashboard/components/warehouse_map.py)

**Sửa lại render function:**
- Vẽ outline phòng (4 walls)
- Vẽ 4 zones với nhãn
- Vẽ shelves đơn giản
- Vẽ **robot marker** (vị trí hiện tại) với trailing path (các vị trí trước đó)
- Vẽ **target marker** (vị trí đích)
- Hiển thị phase label bên cạnh robot marker

---

#### [NEW] [workflow_panel.py](file:///l:/warehouse-ai/warehouse-ai/dashboard/components/workflow_panel.py)

**Panel hiển thị trạng thái workflow:**
- Danh sách 7 bước với checkbox (✅ done / 🔄 current / ⬜ pending)
- Progress bar tổng thể
- Thông tin đơn hàng hiện tại
- Battery + position

---

#### [MODIFY] [decision_panel.py](file:///l:/warehouse-ai/warehouse-ai/dashboard/components/decision_panel.py)

- Giữ nguyên các function navigation + supervisor hiện tại
- Thêm function `render_event_timeline(events: list[str])` để hiển thị timeline sự kiện

---

### Component 4: Cleanup & Config

---

#### [MODIFY] [requirements.txt](file:///l:/warehouse-ai/warehouse-ai/requirements.txt)

- Không cần thêm dependency mới (Streamlit, matplotlib, plotly, numpy, pandas đã có)

#### [DELETE KHÔNG CẦN] sensor_charts.py

- **Giữ nguyên** file `sensor_charts.py` hiện tại (không xóa), nhưng dashboard mới sẽ không import nó nữa. Có thể dùng lại sau khi mở rộng.

---

## Tóm tắt files thay đổi

| Thao tác | File | Mô tả |
|----------|------|--------|
| **NEW** | `simulator/robot_workflow.py` | State machine 7 bước + SimulationEngine |
| **NEW** | `simulator/shared_state.py` | JSON read/write cho shared state |
| **NEW** | `isaac_scripts/warehouse_room.py` | Tạo phòng 3D trong Isaac Sim |
| **NEW** | `isaac_scripts/spawn_robot.py` | Spawn robot Carter |
| **NEW** | `isaac_scripts/run_workflow.py` | Script chạy workflow trong Isaac Sim |
| **NEW** | `scenes/warehouse_scene.json` | Scene config |
| **NEW** | `dashboard/components/workflow_panel.py` | Panel workflow 7 bước |
| **MODIFY** | `simulator/warehouse_model.py` | Thêm `phase` vào `RobotState` |
| **MODIFY** | `dashboard/app.py` | Viết lại dashboard |
| **MODIFY** | `dashboard/components/warehouse_map.py` | Sửa render map |
| **MODIFY** | `dashboard/components/decision_panel.py` | Thêm event timeline |

---

## Verification Plan

### Automated Tests
```bash
cd l:\warehouse-ai\warehouse-ai

# Test 1: SimulationEngine chạy được 7 phases
python -c "from simulator.robot_workflow import SimulationEngine; e = SimulationEngine(); [e.tick() for _ in range(200)]; print(f'Phase: {e.state.phase}')"

# Test 2: Shared state read/write
python -c "from simulator.shared_state import write_state, read_state; from pathlib import Path; print('OK')"

# Test 3: Dashboard khởi động
python -m streamlit run dashboard/app.py
```

### Manual Verification
1. Chạy Dashboard → xem robot di chuyển qua 7 phases trên floor plan
2. Kiểm tra file `robot_state.json` được tạo đúng format
3. (Khi có Isaac Sim) Chạy `run_workflow.py` → xem robot 3D di chuyển + Dashboard đọc data từ JSON
