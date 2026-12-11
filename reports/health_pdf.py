# Copyright (c) 2026 Rayyan Anwar
"""Create a concise local CACE system health PDF."""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def build_health_pdf(hardware: dict, metrics: dict, score: dict, bottlenecks: dict, upgrades: list[dict]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    story = [Paragraph("CACE · Device Health Report", styles["Title"]),
             Paragraph("Created by Rayyan Anwar · Local report, generated on this device", styles["Normal"]), Spacer(1, 16)]
    rows = [["System", "Detected value"], ["CPU", str(hardware.get("cpu_model", "Unavailable"))],
            ["CPU cores", f'{hardware.get("physical_cores") or "—"} physical / {hardware.get("logical_cores", "—")} logical'],
            ["System RAM", f'{hardware.get("ram_total_gb", "—")} GB'],
            ["Graphics", str(hardware.get("gpu_name") or "Not reported")],
            ["GPU backend", str(hardware.get("backend", "CPU"))],
            ["Free storage", f'{metrics.get("free_disk_gb", "—")} GB'],
            ["CPU / RAM load", f'{metrics.get("cpu_percent", "—")}% / {metrics.get("ram_percent", "—")}%']]
    table = Table(rows, colWidths=[130, 360], repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#394238")), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#c8c8c0")), ("PADDING", (0,0), (-1,-1), 7), ("VALIGN", (0,0), (-1,-1), "TOP")]))
    story += [Paragraph("Detected system", styles["Heading2"]), table, Spacer(1, 14),
              Paragraph("Transparent device indicators", styles["Heading2"]),
              Paragraph(f'Overall readiness: {score["overall_readiness"]}/100 · CPU: {score["cpu_capability"]}/100 · Memory: {score["memory_capacity"]}/100 · Graphics memory: {score["graphics_memory"] if score["graphics_memory"] is not None else "Not scored"}', styles["BodyText"]),
              Paragraph(score["method"], styles["Italic"]), Spacer(1, 12),
              Paragraph("Bottleneck snapshot", styles["Heading2"]),
              Paragraph("Primary constraint: " + str(bottlenecks["primary_constraint"]), styles["BodyText"])]
    for item in bottlenecks["readings"]:
        story.append(Paragraph(f'{item["component"]}: {item["utilization_percent"]}% ({item["status"]})', styles["BodyText"]))
    story += [Spacer(1, 10), Paragraph("Upgrade guidance", styles["Heading2"])]
    for item in upgrades:
        story.append(Paragraph(f'<b>{item["priority"]} · {item["upgrade"]}</b>: {item["suggestion"]} Reason: {item["reason"]}', styles["BodyText"]))
    story += [Spacer(1, 12), Paragraph("Limitations", styles["Heading2"]),
              Paragraph("Scores are transparent capacity indicators, not measured performance rankings. Bottleneck analysis is a live snapshot, not proof of persistent limitation. Upgrade suggestions are heuristic and should be checked against workload requirements and device upgradeability. GPU temperature, power and dedicated VRAM may be unavailable.", styles["BodyText"])]
    doc.build(story)
    return buffer.getvalue()
