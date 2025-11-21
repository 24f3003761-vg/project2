import base64
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

# Create PDF in memory
buffer = BytesIO()
doc = SimpleDocTemplate(buffer, pagesize=A4)
styles = getSampleStyleSheet()
story = []

# --- Page 1 ---
story.append(Paragraph("Sample Report — Page 1", styles["Heading1"]))
data1 = [
    ["Item", "Description", "Quantity", "Unit Price", "Total Amount"],
    ["A001", "Widget Alpha", "3", "19.99", "59.97"],
    ["A002", "Widget Beta", "5", "9.50", "47.50"],
    ["A003", "Widget Gamma", "2", "129.00", "258.00"],
]
table1 = Table(data1, colWidths=[60, 150, 60, 80, 80])
table1.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.grey),
    ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
    ("ALIGN", (2,1), (4,-1), "RIGHT"),
    ("GRID", (0,0), (-1,-1), 0.5, colors.black),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
]))
story.append(table1)
story.append(Spacer(1, 50))

# --- Page 2 ---
story.append(Paragraph("Sample Report — Page 2", styles["Heading1"]))
data2 = [
    ["Service", "Hours", "Rate (USD)", "Line Total"],
    ["Consulting", "10", "150.00", "1500.00"],
    ["Support", "4", "75.00", "300.00"],
    ["Maintenance", "6", "120.00", "720.00"],
]
table2 = Table(data2, colWidths=[120, 50, 80, 80])
table2.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
    ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
    ("ALIGN", (1,1), (3,-1), "RIGHT"),
    ("GRID", (0,0), (-1,-1), 0.5, colors.black),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
]))
story.append(table2)

doc.build(story)

# Encode PDF in base64
pdf_bytes = buffer.getvalue()
b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
buffer.close()

print(b64_pdf[:5000] + "...")  # Print first 500 chars for preview
