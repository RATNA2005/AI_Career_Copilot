from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from typing import Dict, Any, List

def generate_roadmap_pdf(student_name: str, specialization: str, year: str, roadmap: Dict[str, Any], study_plan: List[Dict[str, Any]]) -> bytes:
    """
    Generates a beautifully styled PDF containing the student's career roadmap and study plan.
    Returns the PDF content as bytes.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Styles for Premium Look
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1E3A8A'), # Navy Blue
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=12,
        leading=14,
        textColor=colors.HexColor('#4B5563'), # Gray
        spaceAfter=25
    )
    
    h1_style = ParagraphStyle(
        'DocH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#2563EB'), # Blue
        spaceBefore=18,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1F2937'), # Dark Gray
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=8
    )
    
    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    story = []
    
    # 1. Header Section
    story.append(Paragraph("AI Career Copilot - Custom Career Roadmap", title_style))
    story.append(Paragraph(f"Prepared for: {student_name} | Specialization: {specialization} | {year}", subtitle_style))
    story.append(Spacer(1, 10))
    
    # 2. Student Info Table
    data = [
        [Paragraph("<b>Student Info</b>", body_style), Paragraph("", body_style)],
        [Paragraph("Name:", body_style), Paragraph(student_name, body_style)],
        [Paragraph("Specialization:", body_style), Paragraph(specialization, body_style)],
        [Paragraph("Year of Study:", body_style), Paragraph(year, body_style)]
    ]
    t = Table(data, colWidths=[120, 380])
    t.setStyle(TableStyle([
        ('SPAN', (0,0), (1,0)),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EFF6FF')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1, colors.HexColor('#2563EB')),
        ('LINEBELOW', (0,1), (-1,-1), 0.5, colors.HexColor('#E5E7EB')),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))
    
    # 3. Career Roadmap Milestones
    story.append(Paragraph("Personalized Career Milestones", h1_style))
    
    # Check if roadmap dict has key segments
    phases = [
        ("Short-Term (0-6 months)", roadmap.get("short_term", "")),
        ("Medium-Term (6-12 months)", roadmap.get("medium_term", "")),
        ("Long-Term (1-3 years)", roadmap.get("long_term", ""))
    ]
    
    for phase_title, phase_desc in phases:
        if phase_desc:
            story.append(Paragraph(phase_title, h2_style))
            if isinstance(phase_desc, list):
                for bullet in phase_desc:
                    story.append(Paragraph(f"• {bullet}", bullet_style))
            else:
                # Handle single string descriptions
                paragraphs = phase_desc.split('\n')
                for p in paragraphs:
                    if p.strip().startswith('-') or p.strip().startswith('•') or p.strip().startswith('*'):
                        clean_p = p.strip().lstrip('-*•').strip()
                        story.append(Paragraph(f"• {clean_p}", bullet_style))
                    elif p.strip():
                        story.append(Paragraph(p.strip(), body_style))
            story.append(Spacer(1, 6))
            
    story.append(Spacer(1, 15))
    
    # 4. Study Plan Section
    story.append(Paragraph("Weekly Action & Study Planner", h1_style))
    
    if study_plan:
        for week_item in study_plan:
            week_num = week_item.get("week", week_item.get("week_number", ""))
            tasks = week_item.get("tasks", [])
            topics = week_item.get("topics", "")
            
            story.append(Paragraph(f"Week {week_num}: {topics if topics else 'Focus Area'}", h2_style))
            
            for task in tasks:
                task_txt = task if isinstance(task, str) else task.get("task", "")
                if task_txt:
                    story.append(Paragraph(f"[ ] {task_txt}", bullet_style))
            story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("Check the Weekly Progress dashboard tab to view and check off your active weekly plans.", body_style))
        
    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data
