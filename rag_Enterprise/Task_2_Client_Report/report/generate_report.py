
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak
)
import os

output = "client_report.pdf"
chart = "../charts/rag_metrics_comparison.png"

doc = SimpleDocTemplate(
    output,
    pagesize=A4,
    rightMargin=15*mm,
    leftMargin=15*mm,
    topMargin=13*mm,
    bottomMargin=13*mm
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleCustom",
    parent=styles["Title"],
    fontSize=18,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=8
))
styles.add(ParagraphStyle(
    name="SmallBody",
    parent=styles["BodyText"],
    fontSize=8.5,
    leading=11,
    spaceAfter=5
))
styles.add(ParagraphStyle(
    name="SectionCustom",
    parent=styles["Heading2"],
    fontSize=12,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=6,
    spaceAfter=4
))

story = []

# PAGE 1
story.append(Paragraph("RAG ENTERPRISE - CLIENT REPORT", styles["TitleCustom"]))
story.append(Paragraph("Evaluation Date: 11 December 2026", styles["SmallBody"]))

story.append(Paragraph("1. Executive Summary", styles["SectionCustom"]))
story.append(Paragraph(
    "We tested three RAG configurations using 30 golden questions "
    "to identify the best approach for answering questions from company documents. "
    "Variant A provides the best overall balance of answer support, retrieval quality "
    "and response speed in this evaluation.",
    styles["SmallBody"]
))

story.append(Paragraph("2. Configurations Tested", styles["SectionCustom"]))
data = [
    ["Variant", "Configuration"],
    ["A", "Chunk 256 + Vector Search"],
    ["B", "Chunk 512 + Hybrid Search"],
    ["C", "Chunk 512 + Hybrid Search + Reranker"]
]
t = Table(data, colWidths=[35*mm, 125*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("FONTSIZE", (0,0), (-1,-1), 8),
    ("PADDING", (0,0), (-1,-1), 6)
]))
story.append(t)

story.append(Paragraph("3. Evaluation Results", styles["SectionCustom"]))
data = [
    ["Metric", "Variant A", "Variant B", "Variant C"],
    ["Faithfulness", "96.67%", "96.67%", "93.33%"],
    ["Answer Relevancy", "80.97%", "84.54%", "77.29%"],
    ["Retrieval Precision", "98.25%", "95.92%", "97.61%"],
    ["Context Recall", "100%", "100%", "100%"],
    ["Average Time", "20.93 sec", "29.58 sec", "35.28 sec"]
]
t = Table(data, colWidths=[48*mm, 38*mm, 38*mm, 38*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("FONTSIZE", (0,0), (-1,-1), 7.5),
    ("ALIGN", (1,1), (-1,-1), "CENTER"),
    ("PADDING", (0,0), (-1,-1), 5)
]))
story.append(t)

story.append(Paragraph("4. Understanding the Metrics", styles["SectionCustom"]))
story.append(Paragraph(
    "<b>Faithfulness:</b> Checks whether answers are supported by retrieved information.<br/>"
    "<b>Answer relevancy:</b> Checks whether answers address the question.<br/>"
    "<b>Retrieval precision:</b> Measures how much of the retrieved information is relevant. "
    "Variant A scored highest at 98.25%.<br/>"
    "<b>Context recall:</b> Checks whether the retrieved information contains what is needed. "
    "All variants scored 100% on this test.",
    styles["SmallBody"]
))

story.append(Paragraph("5. Metric Comparison Chart", styles["SectionCustom"]))
if os.path.exists(chart):
    story.append(Image(chart, width=165*mm, height=75*mm))
else:
    story.append(Paragraph("Comparison chart file not found.", styles["SmallBody"]))

story.append(PageBreak())

# PAGE 2
story.append(Paragraph("CLIENT REPORT - RECOMMENDATIONS", styles["TitleCustom"]))

story.append(Paragraph("6. Recommended Configuration", styles["SectionCustom"]))
story.append(Paragraph(
    "<b>Recommended: Variant A - Chunk 256 + Vector Search.</b> "
    "It achieved the highest retrieval precision (98.25%), tied for highest faithfulness "
    "(96.67%), 100% context recall and the fastest average response time (20.93 seconds). "
    "Variant B achieved the highest answer relevancy (84.54%), so it may be considered "
    "when answer relevancy is the highest priority.",
    styles["SmallBody"]
))

story.append(Paragraph("7. Can We Trust It?", styles["SectionCustom"]))
story.append(Paragraph(
    "The results are encouraging for a controlled pilot. However, the system should not "
    "be treated as a perfect source of truth. The scores come from 30 prepared questions "
    "and do not guarantee the accuracy of every future answer. Important answers should "
    "be checked against the original company documents.",
    styles["SmallBody"]
))

story.append(Paragraph("8. What If It Is Wrong?", styles["SectionCustom"]))
story.append(Paragraph(
    "The system should show the company documents supporting its answers. Users should "
    "verify those sources. When information is missing, unclear or conflicting, the system "
    "should say it cannot answer confidently and send the question to a human reviewer. "
    "Incorrect answers should be recorded and used for improvement.",
    styles["SmallBody"]
))

story.append(Paragraph("9. Known Limitations", styles["SectionCustom"]))
story.append(Paragraph(
    "- Only 30 golden questions were evaluated.<br/>"
    "- Real customer questions may be more varied or ambiguous.<br/>"
    "- Results depend on the quality and freshness of company documents.<br/>"
    "- Response times can change under production load.<br/>"
    "- Reported estimated API cost is zero for all variants; actual operating cost "
    "has not been verified.",
    styles["SmallBody"]
))

story.append(Paragraph("10. Next Steps", styles["SectionCustom"]))
story.append(Paragraph(
    "1. Run a controlled pilot using Variant A.<br/>"
    "2. Expand testing with real-world customer questions.<br/>"
    "3. Display source references with answers.<br/>"
    "4. Introduce human review for important or uncertain answers.<br/>"
    "5. Monitor accuracy, response time, user feedback and actual costs.",
    styles["SmallBody"]
))

story.append(Spacer(1, 8))
story.append(Paragraph(
    "<b>Conclusion:</b> Variant A is the strongest candidate in this evaluation. "
    "We recommend a monitored pilot with source verification and human oversight "
    "before wider deployment.",
    styles["SmallBody"]
))

doc.build(story)

print("Client report PDF created successfully:", output)
