from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from app.models import Meeting

def generate_pdf(meeting: Meeting) -> bytes:
    """Generate PDF from meeting data"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=12
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=8,
        spaceBefore=12
    )
    
    # Title
    story.append(Paragraph("MEETING MINUTES OF MEETING", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # DATE
    story.append(Paragraph("<b>DATE:</b>", heading_style))
    story.append(Paragraph(str(meeting.date), styles['Normal']))
    story.append(Spacer(1, 0.1*inch))
    
    # TIME
    story.append(Paragraph("<b>TIME:</b>", heading_style))
    story.append(Paragraph(meeting.time.strftime("%H:%M"), styles['Normal']))
    story.append(Spacer(1, 0.1*inch))
    
    # SUBJECT
    story.append(Paragraph("<b>SUBJECT:</b>", heading_style))
    story.append(Paragraph(meeting.subject, styles['Normal']))
    story.append(Spacer(1, 0.1*inch))
    
    # DISCUSSED POINTS
    story.append(Paragraph("<b>DISCUSSED POINTS:</b>", heading_style))
    if meeting.discussed_points:
        for point in meeting.discussed_points:
            story.append(Paragraph(f"• {point}", styles['Normal']))
    else:
        story.append(Paragraph("None", styles['Normal']))
    story.append(Spacer(1, 0.1*inch))
    
    # ACTION ITEMS
    story.append(Paragraph("<b>ACTION ITEMS:</b>", heading_style))
    if meeting.action_items:
        data = [["Task", "Owner", "Due Date"]]
        for item in meeting.action_items:
            data.append([
                item.get("description", ""),
                item.get("owner", ""),
                item.get("dueDate", "")
            ])
        
        table = Table(data, colWidths=[3*inch, 2*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
    else:
        story.append(Paragraph("None", styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

