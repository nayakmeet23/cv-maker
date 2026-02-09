from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.units import inch, mm
from io import BytesIO
from typing import Dict, List, Any

class ModernCV:
    def __init__(self, buffer, template_name='professional'):
        self.template_name = template_name
        # Primary color defaults
        if self.template_name == 'modern':
            self.primary_color = colors.Color(0.06, 0.73, 0.51) # Green accent
            self.secondary_color = colors.Color(0.06, 0.09, 0.16) # Dark background
        elif self.template_name == 'minimal':
            self.primary_color = colors.black
            self.secondary_color = colors.white
        else: # professional (default)
            self.primary_color = colors.Color(0.05, 0.35, 0.65)  # Dark Blue
            self.secondary_color = colors.white

        self.doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )
        self.elements = []
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        if self.template_name == 'minimal':
            self._setup_minimal_styles()
        elif self.template_name == 'modern':
            self._setup_modern_styles()
        else:
            self._setup_professional_styles()

    def _setup_professional_styles(self):
        # Original styles
        self.styles.add(ParagraphStyle(
            name='NameTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.black,
            alignment=TA_CENTER,
            spaceAfter=10,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ContactInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.darkgray,
            alignment=TA_CENTER,
            spaceAfter=20
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=self.primary_color,
            borderPadding=(0, 0, 5, 0),
            spaceBefore=15,
            spaceAfter=10,
            fontName='Helvetica-Bold',
            textTransform='uppercase'
        ))
        
        self._add_common_item_styles()

    def _setup_minimal_styles(self):
        # Black & White, Serif fonts
        self.styles.add(ParagraphStyle(
            name='NameTitle',
            parent=self.styles['Heading1'],
            fontSize=22,
            textColor=colors.black,
            alignment=TA_LEFT,
            spaceAfter=5,
            fontName='Times-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ContactInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            alignment=TA_LEFT,
            spaceAfter=20,
            fontName='Times-Roman'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=colors.black,
            borderPadding=(0, 0, 2, 0),
            spaceBefore=15,
            spaceAfter=8,
            fontName='Times-Bold',
            textTransform='uppercase'
        ))
        
        self._add_common_item_styles(font_name='Times-Bold', body_font='Times-Roman')

    def _setup_modern_styles(self):
        # Bold, different alignment
        self.styles.add(ParagraphStyle(
            name='NameTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=self.secondary_color,
            alignment=TA_LEFT,
            spaceAfter=5,
            fontName='Helvetica-Bold',
            textTransform='uppercase'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ContactInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.darkgray,
            alignment=TA_LEFT,
            spaceAfter=25
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.white,
            backColor=self.secondary_color,
            borderPadding=(5, 10, 5, 10),
            spaceBefore=15,
            spaceAfter=10,
            fontName='Helvetica-Bold',
            textTransform='uppercase',
            borderRadius=4
        ))
        
        self._add_common_item_styles()

    def _add_common_item_styles(self, font_name='Helvetica-Bold', body_font='Helvetica'):
        self.styles.add(ParagraphStyle(
            name='ItemTitle',
            parent=self.styles['Normal'],
            fontSize=11,
            fontName=font_name,
            spaceAfter=2
        ))
        
        self.styles.add(ParagraphStyle(
            name='ItemSubtitle',
            parent=self.styles['Normal'],
            fontSize=10,
            fontName=f'{body_font}-Oblique' if 'Times' in body_font else 'Helvetica-Oblique',
            textColor=colors.black,
            spaceAfter=4
        ))
        
        self.styles.add(ParagraphStyle(
            name='ItemMeta',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.gray,
            alignment=TA_RIGHT,
            fontName=body_font
        ))
        
        self.styles.add(ParagraphStyle(
            name='CVBodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName=body_font
        ))
        
        self.styles.add(ParagraphStyle(
            name='BulletPoint',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            leftIndent=15,
            bulletIndent=0,
            spaceAfter=2,
            fontName=body_font
        ))

    def _add_section_header(self, title: str):
        self.elements.append(Paragraph(title.upper(), self.styles['SectionHeader']))
        
        # Add a line under the header (only if not 'modern' because modern has background)
        if self.template_name != 'modern':
            self.elements.append(HRFlowable(
                width="100%", 
                thickness=1, 
                color=self.primary_color, 
                spaceBefore=1, 
                spaceAfter=10
            ))

    def add_profile(self, profile: Dict[str, Any]):
        if not profile:
            return

        # Name
        self.elements.append(Paragraph(profile.get('full_name', 'Your Name'), self.styles['NameTitle']))
        
        # Contact Line
        contact_parts = []
        if profile.get('email'):
            contact_parts.append(profile['email'])
        if profile.get('phone'):
            contact_parts.append(profile['phone'])
        if profile.get('location'):
            contact_parts.append(profile['location'])
        if profile.get('linkedin_url'):
            contact_parts.append(f"LinkedIn: {profile['linkedin_url']}")
        if profile.get('website_url'):
            contact_parts.append(f"Website: {profile['website_url']}")
            
        self.elements.append(Paragraph(" • ".join(contact_parts), self.styles['ContactInfo']))
        
        # Bio / Summary
        if profile.get('bio'):
            self._add_section_header("Professional Summary")
            self.elements.append(Paragraph(profile['bio'], self.styles['CVBodyText']))

    def add_experiences(self, experiences: List[Dict[str, Any]]):
        if not experiences:
            return
            
        self._add_section_header("Experience")
        
        for exp in experiences:
            # Title table (Left: Role/Company, Right: Date/Location)
            title_text = f"{exp.get('role', '')} at {exp.get('company', '')}"
            date_text = f"{exp.get('start_date', '')} - {exp.get('end_date', 'Present')}"
            if exp.get('location'):
                date_text += f", {exp.get('location')}"
                
            data = [
                [Paragraph(title_text, self.styles['ItemTitle']), 
                 Paragraph(date_text, self.styles['ItemMeta'])]
            ]
            
            t = Table(data, colWidths=[4*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('ALIGN', (0,0), (0,0), 'LEFT'),
                ('ALIGN', (1,0), (1,0), 'RIGHT'),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            self.elements.append(t)
            self.elements.append(Spacer(1, 4))
            
            # Summary
            if exp.get('summary'):
                self.elements.append(Paragraph(exp['summary'], self.styles['CVBodyText']))
                
            # Bullets
            if exp.get('description_bullets'):
                bullets = []
                for b in exp['description_bullets']:
                    # Assuming b is a string or dict with 'text'
                    text = b.get('text', b) if isinstance(b, dict) else b
                    bullets.append(ListItem(Paragraph(text, self.styles['BulletPoint']), bulletColor=self.primary_color))
                
                self.elements.append(ListFlowable(bullets, bulletType='bullet', start='circle'))
                
            self.elements.append(Spacer(1, 10))

    def add_projects(self, projects: List[Dict[str, Any]]):
        if not projects:
            return
            
        self._add_section_header("Projects")
        
        for proj in projects:
            title_text = proj.get('title', 'Untitled Project')
            if proj.get('role'):
                title_text += f" - {proj.get('role')}"
            
            # Header
            self.elements.append(Paragraph(title_text, self.styles['ItemTitle']))
            
            # Link/Tech Stack
            meta_parts = []
            if proj.get('link'):
                meta_parts.append(proj['link'])
            if proj.get('technologies'):
                meta_parts.append(f"Tech: {proj['technologies']}")
            
            if meta_parts:
                self.elements.append(Paragraph(" | ".join(meta_parts), self.styles['ItemSubtitle']))
                
            # Description
            if proj.get('description'):
                self.elements.append(Paragraph(proj['description'], self.styles['CVBodyText']))
                
            # Bullets
            if proj.get('highlights'):
                bullets = []
                for h in proj['highlights']:
                     text = h.get('text', h) if isinstance(h, dict) else h
                     bullets.append(ListItem(Paragraph(text, self.styles['BulletPoint']), bulletColor=self.primary_color))
                self.elements.append(ListFlowable(bullets, bulletType='bullet', start='circle'))
                
            self.elements.append(Spacer(1, 8))

    def add_education(self, education_list: List[Dict[str, Any]]):
        if not education_list:
            return
            
        self._add_section_header("Education")
        
        for edu in education_list:
            # Line 1: University and Location
            uni_text = edu.get('institution', '')
            loc_text = edu.get('location', '')
            
            data1 = [
                [Paragraph(uni_text, self.styles['ItemTitle']), 
                 Paragraph(loc_text, self.styles['ItemMeta'])]
            ]
            t1 = Table(data1, colWidths=[4*inch, 2.5*inch])
            t1.setStyle(TableStyle([
                ('ALIGN', (0,0), (0,0), 'LEFT'),
                ('ALIGN', (1,0), (1,0), 'RIGHT'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            self.elements.append(t1)
            
            # Line 2: Degree and Date
            degree_text = f"{edu.get('degree', '')} in {edu.get('field_of_study', '')}"
            date_text = f"{edu.get('start_year', '')} - {edu.get('end_year', '')}"
            
            data2 = [
                [Paragraph(degree_text, self.styles['ItemSubtitle']), 
                 Paragraph(date_text, self.styles['ItemMeta'])]
            ]
            t2 = Table(data2, colWidths=[4*inch, 2.5*inch])
            t2.setStyle(TableStyle([
                ('ALIGN', (0,0), (0,0), 'LEFT'),
                ('ALIGN', (1,0), (1,0), 'RIGHT'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            self.elements.append(t2)
            
            # Grade/honors
            if edu.get('grade'):
                self.elements.append(Paragraph(f"Grade/Honors: {edu['grade']}", self.styles['CVBodyText']))
                
            self.elements.append(Spacer(1, 6))

    def add_skills(self, skills: List[Any]): # Changed type hint to split generic Any
        if not skills:
            return
            
        self._add_section_header("Skills")
        
        # Group skills by category if possible, otherwise just list
        # Handle both list of strings and list of dicts
        categories = {}
        uncategorized = []
        
        for s in skills:
            if isinstance(s, dict):
                cat = s.get('category', 'Others') or 'Others'
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(s.get('name', ''))
            else:
                # String case
                uncategorized.append(str(s))
                
        # Render categorized skills
        for cat, skill_names in categories.items():
            if skill_names:
                self.elements.append(Paragraph(f"<b>{cat}:</b> {', '.join(skill_names)}", self.styles['CVBodyText']))
                
        # Render uncategorized skills
        if uncategorized:
            label = "Skills" if not categories else "Others"
            self.elements.append(Paragraph(f"<b>{label}:</b> {', '.join(uncategorized)}", self.styles['CVBodyText']))

    def add_certifications(self, certs: List[Dict[str, Any]]):
        if not certs:
            return
            
        self._add_section_header("Certifications")
        
        for cert in certs:
            text = f"<b>{cert.get('name')}</b> - {cert.get('issuer')}"
            if cert.get('date'):
                 text += f" ({cert['date']})"
            self.elements.append(Paragraph(text, self.styles['CVBodyText']))

    def add_volunteering(self, volunteering: List[Dict[str, Any]]):
        if not volunteering:
            return
            
        self._add_section_header("Volunteering")
        
        for vol in volunteering:
            title = f"{vol.get('role', '')} at {vol.get('organization', '')}"
            date_str = f"{vol.get('start_date', '')} - {vol.get('end_date', 'Present')}"
            
            data = [
                 [Paragraph(title, self.styles['ItemTitle']), 
                  Paragraph(date_str, self.styles['ItemMeta'])]
            ]
            t = Table(data, colWidths=[4*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('ALIGN', (0,0), (0,0), 'LEFT'),
                ('ALIGN', (1,0), (1,0), 'RIGHT'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            self.elements.append(t)
            
            if vol.get('summary'):
                self.elements.append(Paragraph(vol['summary'], self.styles['CVBodyText']))
            
            self.elements.append(Spacer(1, 6))

    def generate(self, data: Dict[str, Any]):
        # Data is the aggregated object from frontend config
        
        # Profile is mandatory
        self.add_profile(data.get('profile', {}))
        
        # Dynamic sections based on order in data
        # Check if 'sections' key exists with order, otherwise use default order
        sections = data.get('sections', ['experience', 'education', 'projects', 'skills', 'certifications', 'volunteering'])
        
        for section in sections:
            if section == 'experience':
                self.add_experiences(data.get('experience', []))
            elif section == 'education':
                self.add_education(data.get('education', []))
            elif section == 'projects':
                self.add_projects(data.get('projects', []))
            elif section == 'skills':
                self.add_skills(data.get('skills', []))
            elif section == 'certifications':
                self.add_certifications(data.get('certifications', []))
            elif section == 'volunteering':
                self.add_volunteering(data.get('volunteering', []))
                
        self.doc.build(self.elements)
