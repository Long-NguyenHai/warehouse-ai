import os
import sys
import subprocess

# 1. Ensure python-docx is installed
try:
    import docx
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    print("python-docx is not installed. Installing it now...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
        import docx
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        print("python-docx installed successfully.")
    except Exception as e:
        print(f"Failed to install python-docx: {e}")
        print("Please install it manually using: pip install python-docx")
        sys.exit(1)

def create_report():
    doc = docx.Document()
    
    # Define styles & colors
    PRIMARY_COLOR = RGBColor(15, 23, 42)      # Dark slate
    SECONDARY_COLOR = RGBColor(51, 65, 85)    # Grey slate
    ACCENT_COLOR = RGBColor(239, 68, 68)      # Warning red
    
    # Title
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_p.add_run("Homework Assignment 2: Dashboards, Alerts, and Decision-Making in Digital Twins")
    title_run.font.name = "Arial"
    title_run.font.size = Pt(20)
    title_run.font.bold = True
    title_run.font.color.rgb = PRIMARY_COLOR
    
    # Subtitle
    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = sub_p.add_run("WarehouseMind — Alerts & Decision-Support System")
    sub_run.font.name = "Arial"
    sub_run.font.size = Pt(15)
    sub_run.font.bold = True
    sub_run.font.color.rgb = SECONDARY_COLOR
    
    # Meta Info
    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_run = meta_p.add_run("Student: Nguyen Hai Long - 1010056\nDate: August 2, 2026\nPlatform: Python + Streamlit + Plotly + Custom Simulation Engine")
    meta_run.font.name = "Arial"
    meta_run.font.size = Pt(11)
    meta_run.font.italic = True
    
    doc.add_paragraph().paragraph_format.space_after = Pt(24) # Spacing
    
    def add_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.bold = True
        if level == 1:
            run.font.size = Pt(14)
            run.font.color.rgb = PRIMARY_COLOR
        else:
            run.font.size = Pt(12)
            run.font.color.rgb = SECONDARY_COLOR
        return p

    def add_body(text, bold_prefix=None, space_after=Pt(6)):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = space_after
        p.paragraph_format.line_spacing = 1.15
        
        if bold_prefix:
            run_pre = p.add_run(bold_prefix)
            run_pre.font.name = "Calibri"
            run_pre.font.size = Pt(11)
            run_pre.font.bold = True
            
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(11)
        return p

    def add_bullet(text, bold_prefix=None):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        
        if bold_prefix:
            run_pre = p.add_run(bold_prefix)
            run_pre.font.name = "Calibri"
            run_pre.font.size = Pt(11)
            run_pre.font.bold = True
            
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(11)
        return p

    # 1. Scenario Overview
    add_heading("1. Scenario Overview")
    add_body(
        "The WarehouseMind Digital Twin monitors the real-time operational status, progress, "
        "and physical battery health of an autonomous mobile robot (AMR) performing warehouse order fulfillment tasks. "
        "The digital twin tracks four primary telemetry variables:"
    )
    add_bullet(
        " Measures the remaining electrical capacity of the robot. "
        "This variable is crucial for preventing the robot from shutting down in active traffic lanes.",
        bold_prefix="Battery_Level (Mức pin - %):"
    )
    add_bullet(
        " Measures how far along the robot is in its current workflow phase "
        "(e.g., traveling to storage shelves or packing stations).",
        bold_prefix="Phase_Progress (Tiến trình tác vụ - %):"
    )
    add_bullet(
        " Tracks the total elapsed time of the active fulfillment cycle, "
        "helping operators measure throughput and identify latency.",
        bold_prefix="Cycle_Time (Thời gian chu kỳ - giây):"
    )
    add_bullet(
        " Measures the operational health index and risk status of the AMR. "
        "The score starts at 100 (Perfect) and dynamically degrades based on warning alerts (-30) and critical battery levels (-50).",
        bold_prefix="Health_Index (Chỉ số sức khỏe - 0-100):"
    )
    add_body(
        "The simulation advances the robot through a 7-step fulfillment workflow: "
        "Receive Order → Confirm Item → Find Location → Pick → Pack → Label → Move to Shipping."
    )

    # 2. Application Use Case
    add_heading("2. Application Use Case")
    add_body(
        "In high-throughput logistics warehouses, unplanned robot downtime can paralyze sorting lanes "
        "and cause cascading delays. This digital twin supports two critical operational use cases:"
    )
    add_bullet(
        " By monitoring Battery_Level, the twin alerts warehouse managers "
        "before a robot depletes its power mid-lane, allowing the system to preemptively reroute it.",
        bold_prefix="Preventing Middle-of-Workflow Depletion:"
    )
    add_bullet(
        " If a robot encounters an unexpected obstacle (e.g., fallen boxes "
        "or human traffic) and remains in the Find Location path planning phase for too long, "
        "the system triggers a warning so operators can inspect the floor or initiate rerouting.",
        bold_prefix="Stuck/Deadlock Detection:"
    )

    # 3. Thresholds & Alert Rules
    add_heading("3. Thresholds & Alert Rules")
    add_body(
        "To translate raw telemetry into actionable operational insights, the digital twin application "
        "layer implements a rule-based alerting engine with two primary rules:"
    )
    
    add_heading("Rule 1: Emergency Charging Alert (Critical - Red)", level=2)
    add_bullet("Battery_Level < 15%", bold_prefix="Threshold: ")
    add_bullet("Critical (Đỏ)", bold_prefix="Severity: ")
    add_bullet(
        "Triggered when the robot's battery drops below 15%. This level represents the minimum "
        "energy required to safely return to the Receiving zone without completely draining.",
        bold_prefix="Trigger: "
    )
    
    add_heading("Rule 2: Path Stuck Alert (Warning - Yellow)", level=2)
    add_bullet("Robot Phase == Find Location and duration in this phase > 5.0 seconds.", bold_prefix="Threshold: ")
    add_bullet("Warning (Vàng)", bold_prefix="Severity: ")
    add_bullet(
        "Under normal conditions, the path planning step takes less than 1.0 second. If the robot "
        "remains stuck in Find Location for more than 5.0 seconds, it indicates a pathfinding failure or physical deadlock.",
        bold_prefix="Trigger: "
    )

    # 4. Decision Logic & Feedback Loop
    add_heading("4. Decision Logic & Feedback Loop")
    add_body(
        "The digital twin includes automated feedback loops to mitigate risks without requiring immediate operator action."
    )
    
    add_heading("4.1. Automatic Rerouting (Decision Logic)", level=2)
    add_body(
        "When Rule 1 is violated (Battery_Level < 15.0%), the decision layer intercepts the robot's "
        "state machine and forces the phase from its active task to RETURN_TO_CHARGING."
    )
    add_bullet(
        " The target coordinates are overridden to the charging dock position (3.0, 2.0, 0.0) in the Receiving zone.",
        bold_prefix="Target Position Override:"
    )
    add_bullet(
        " The robot immediately halts its current order and begins traveling to the charging zone.",
        bold_prefix="Workflow Interruption:"
    )

    add_heading("4.2. Safety Shutdown Loop (Bonus Feature)", level=2)
    add_body(
        "To protect lithium-ion batteries from deep discharge damage, a secondary feedback loop is implemented:"
    )
    add_bullet("If Battery_Level < 10.0%", bold_prefix="Trigger: ")
    add_bullet("The simulation engine triggers a Safety Shutdown/Pause (playing = False) to preserve remaining power.", bold_prefix="Action: ")
    add_bullet(
        "The robot's avatar on the 2D Floor Plan and 3D Room visualization instantly changes color from Blue to Red (#ef4444) to visually stand out.",
        bold_prefix="Visualization feedback: "
    )

    # 5. Dashboard Implementation & Wireframe Description
    add_heading("5. Dashboard Implementation & Wireframe Description")
    add_body("The dashboard is built using Python and Streamlit to provide a real-time monitoring interface.")
    
    add_heading("5.1. Dashboard Layout & Components", level=2)
    add_bullet("Custom CSS styling displaying 'WarehouseMind — 2D / 3D Robot Workflow Monitor'.", bold_prefix="Top Title Header: ")
    add_bullet(
        "Dynamically displays warning banners: st.warning(...) for Rule 2 (Yellow) stuck warnings, "
        "and st.error(...) for Rule 1 (Red) critical battery levels.",
        bold_prefix="Active Alerts Banner: "
    )
    add_bullet(
        "Displays real-time KPIs across 6 columns (Phase, Phase Progress, Total Progress, Battery Level, Health Index, Cycle Time). "
        "The Health Index dynamically changes color from Green (Healthy) to Yellow (Degraded) or Red (Critical).",
        bold_prefix="Metrics Row (6 Cards): "
    )
    add_bullet(
        "Left 2D Floor Plan shows zones, shelves, stations, robot path trail, and charging docks. "
        "Right 3D Warehouse Room shows the physical room in 3D using Plotly.",
        bold_prefix="Split Visualization View: "
    )
    add_bullet(
        "Workflow progress checklist, Event Timeline, and Alert History Log ('lưu vết' alerts).",
        bold_prefix="Bottom Panel: "
    )
    add_bullet("Includes a 'Simulate Battery Level (%)' slider and 'Force stuck in Find Location' toggle.", bold_prefix="Interactive Sidebar: ")

    # 6. Screenshots of the Working Dashboard
    add_heading("6. Screenshots of the Working Dashboard")
    add_body("[Screenshot Placeholder 1: Full Dashboard View - Normal Operation with 100% Health Index]")
    add_body("[Screenshot Placeholder 2: Stuck Warning Active (Yellow Banner and Health Index at 70)]")
    add_body("[Screenshot Placeholder 3: Critical Battery < 15% (Red Banner, Health Index at 50, and Route Redirected)]")
    add_body("[Screenshot Placeholder 4: Safety Shutdown < 10% (Simulation Paused, Health Index at 5, and Robot Colored Red)]")

    # 7. Reflection, Usability & Limitations
    add_heading("7. Reflection, Usability & Limitations")
    
    add_heading("7.1. Usability Insights", level=2)
    add_body(
        "The implementation of synchronized 2D/3D maps combined with real-time alert banners significantly "
        "reduces the cognitive load on warehouse operators. Visual warnings immediately draw attention "
        "to the specific robot in distress, while the automatically triggered charging redirection "
        "prevents traffic blockages. The addition of a dynamic Health Index scoring system "
        "provides clear metrics for warehouse maintenance teams."
    )
    
    add_heading("7.2. System Limitations", level=2)
    add_bullet(
        "Since the simulation runs in a web browser without Isaac Sim, "
        "it relies on mathematical distance ticks rather than actual wheel traction and physical collision bounds.",
        bold_prefix="Lack of Physics Collision in Standalone Mode: "
    )
    add_bullet(
        "The current battery drain model is deterministic based on speed and distance. "
        "Factors like payload weight and battery degradation would introduce non-linear drain curves in real systems.",
        bold_prefix="Simple Battery Model: "
    )
    add_bullet(
        "The feedback loop changes the simulated state, but does not send control packets "
        "back to a physical robot actuator.",
        bold_prefix="One-Way Control (Simulated): "
    )
    
    add_heading("7.3. Future Improvements", level=2)
    add_bullet("Integrating MQTT or WebSockets to feed real telemetry from actual AMRs.", bold_prefix="Integration with Real Sensors: ")
    add_bullet("Utilizing predictive maintenance algorithms to forecast battery degradation.", bold_prefix="Machine Learning Triggers: ")

    # Save Document
    output_path = os.path.join(os.path.dirname(__file__), "WarehouseMind_Assignment_2_Report.docx")
    doc.save(output_path)
    print(f"Report saved successfully as DOCX to: {output_path}")

if __name__ == "__main__":
    create_report()
