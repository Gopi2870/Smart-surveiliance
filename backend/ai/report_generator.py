import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def generate_pdf_report(incident, detections, output_dir="uploads/reports"):
    os.makedirs(output_dir, exist_ok=True)
    report_filename = f"Report_INC_{incident.id}.pdf"
    report_path = os.path.join(output_dir, report_filename)
    
    doc = SimpleDocTemplate(report_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("Smart Surveillance System - Incident Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))
    
    # Incident Details
    story.append(Paragraph(f"<b>Incident ID:</b> {incident.id}", styles['Normal']))
    story.append(Paragraph(f"<b>File Name:</b> {incident.file_name}", styles['Normal']))
    story.append(Paragraph(f"<b>Status:</b> {incident.status}", styles['Normal']))
    story.append(Paragraph(f"<b>Date:</b> {incident.created_at.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Detections Table
    if detections:
        story.append(Paragraph("<b>Detections Found:</b>", styles['Heading2']))
        data = [["Type", "Confidence", "Severity"]]
        for d in detections:
            data.append([d.detection_type, f"{(d.confidence * 100):.1f}%", d.severity])
            
        table = Table(data, colWidths=[150, 100, 100])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("<b>No abnormal events detected.</b>", styles['Normal']))
        
    doc.build(story)
    return f"/reports/{report_filename}"
