from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from app.models import Meeting

def generate_docx(meeting: Meeting) -> bytes:
    """Generate DOCX from meeting data"""
    doc = Document()
    
    # Title
    title = doc.add_heading('MEETING MINUTES OF MEETING', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # DATE
    doc.add_heading('DATE:', level=2)
    doc.add_paragraph(str(meeting.date))
    
    # TIME
    doc.add_heading('TIME:', level=2)
    doc.add_paragraph(meeting.time.strftime("%H:%M"))
    
    # SUBJECT
    doc.add_heading('SUBJECT:', level=2)
    doc.add_paragraph(meeting.subject)
    
    # DISCUSSED POINTS
    doc.add_heading('DISCUSSED POINTS:', level=2)
    if meeting.discussed_points:
        for point in meeting.discussed_points:
            p = doc.add_paragraph(point, style='List Bullet')
    else:
        doc.add_paragraph('None')
    
    # ACTION ITEMS
    doc.add_heading('ACTION ITEMS:', level=2)
    if meeting.action_items:
        table = doc.add_table(rows=1, cols=3)
        table.style = 'Light Grid Accent 1'
        
        # Header row
        header_cells = table.rows[0].cells
        header_cells[0].text = 'Task'
        header_cells[1].text = 'Owner'
        header_cells[2].text = 'Due Date'
        
        # Make header bold
        for cell in header_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True
        
        # Data rows
        for item in meeting.action_items:
            row_cells = table.add_row().cells
            row_cells[0].text = item.get("description", "")
            row_cells[1].text = item.get("owner", "")
            row_cells[2].text = item.get("dueDate", "")
    else:
        doc.add_paragraph('None')
    
    # Save to bytes
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

