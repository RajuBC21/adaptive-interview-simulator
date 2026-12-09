from io import BytesIO
from collections import defaultdict
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def build_report(seniority, history, summary) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("Interview Score Report", styles["Title"]),
             Paragraph(f"Seniority level: {seniority}", styles["Normal"]),
             Spacer(1, 12)]

    # Competency averages
    groups = defaultdict(list)
    for t in history:
        groups[t["competency"]].append(t["score"])
    rows = [["Competency", "Avg Score (/10)"]]
    for comp, scores in groups.items():
        rows.append([comp, f"{sum(scores)/len(scores):.1f}"])
    overall = sum(t["score"] for t in history) / len(history)
    rows.append(["OVERALL", f"{overall:.1f}"])

    table = Table(rows, colWidths=[300, 120])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story += [table, Spacer(1, 16)]

    story.append(Paragraph("Summary", styles["Heading2"]))
    story.append(Paragraph(summary["overall_summary"], styles["Normal"]))
    story.append(Paragraph("Strengths", styles["Heading3"]))
    for s in summary["strengths"]:
        story.append(Paragraph(f"• {s}", styles["Normal"]))
    story.append(Paragraph("Areas to improve", styles["Heading3"]))
    for s in summary["improvements"]:
        story.append(Paragraph(f"• {s}", styles["Normal"]))
    story.append(Paragraph(f"Recommendation: {summary['recommendation']}", styles["Heading3"]))

    story.append(Spacer(1, 12))
    story.append(Paragraph("Question-by-question", styles["Heading2"]))
    for i, t in enumerate(history, 1):
        story.append(Paragraph(f"<b>Q{i}:</b> {t['question']}", styles["Normal"]))
        story.append(Paragraph(f"<b>Answer:</b> {t['answer']}", styles["Normal"]))
        story.append(Paragraph(f"<b>Score:</b> {t['score']}/10 – {t['feedback']}", styles["Normal"]))
        story.append(Spacer(1, 8))

    doc.build(story)
    return buffer.getvalue()
