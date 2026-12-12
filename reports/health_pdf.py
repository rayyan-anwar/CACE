# Copyright (c) 2026 Rayyan Anwar
"""Generate a portable local PDF health report; no report is uploaded."""
from io import BytesIO
from datetime import datetime, timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def build_health_pdf(hardware, metrics, score, bottlenecks, upgrades):
    stream=BytesIO()
    doc=SimpleDocTemplate(stream,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet()
    story=[Paragraph("CACE · Device Health Report",styles["Title"]),
           Paragraph("Created by Rayyan Anwar · "+datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),styles["Normal"]),Spacer(1,14)]
    rows=[["Metric","Observed"],["CPU",str(hardware.get("cpu_model","Unknown"))],
          ["Logical CPU threads",str(hardware.get("logical_cores","Unknown"))],
          ["System RAM",str(hardware.get("ram_total_gb","Unknown"))+" GB"],
          ["Graphics adapter",str(hardware.get("gpu_name") or "Not detected")],
          ["Compute backend",str(hardware.get("backend","CPU"))],
          ["Live CPU utilization",str(metrics.get("cpu_percent",0))+"%"],
          ["Live RAM utilization",str(metrics.get("ram_percent",0))+"%"],
          ["Device readiness index",str(score["overall"])+"/100"]]
    table=Table(rows,colWidths=[190,300]);table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#343b35")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),.4,colors.HexColor("#c9c9c0")),("PADDING",(0,0),(-1,-1),7),
        ("VALIGN",(0,0),(-1,-1),"TOP")]))
    story += [table,Spacer(1,16),Paragraph("Bottleneck findings",styles["Heading2"])]
    for item in bottlenecks:
        story.append(Paragraph(f"<b>{item['severity']} · {item['component']}</b>: {item['evidence']}. {item['action']}",styles["BodyText"]))
        story.append(Spacer(1,5))
    story.append(Paragraph("Upgrade guidance",styles["Heading2"]))
    for item in upgrades:
        story.append(Paragraph(f"<b>{item['priority']} · {item['upgrade']}</b>: {item['reason']} {item['advice']}",styles["BodyText"]))
        story.append(Spacer(1,5))
    story += [Spacer(1,12),Paragraph("Scoring note: "+score["method"]+" Readings are snapshots and recommendations are advisory, not a diagnosis or compatibility guarantee.",styles["Italic"])]
    doc.build(story)
    return stream.getvalue()
