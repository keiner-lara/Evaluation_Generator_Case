# app/infra/pdf/fpdf_service.py

from fpdf import FPDF
import io
from typing import Dict, Any
from app.domain.interfaces import PDFGenerator 

def sanitize_text(text: str) -> str:
    if not text: return ""
    replacements = {"\u2022": "-", "\u2013": "-", "\u2014": "--", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "…": "..."}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text.encode('latin-1', 'replace').decode('latin-1')

class EvaluationPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            self.set_font('helvetica', 'B', 14)
            self.cell(0, 10, sanitize_text('Simulación de Caso de Evaluación'), align='L', new_x="LMARGIN", new_y="NEXT")
            self.ln(2)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}/{{nb}}', align='C')

    def chapter_title(self, label):
        self.set_font('helvetica', 'B', 12)
        self.set_fill_color(220, 230, 240) 
        self.cell(0, 8, sanitize_text(label), new_x="LMARGIN", new_y="NEXT", fill=True)
        self.ln(4)

    def chapter_body(self, text):
        self.set_font('helvetica', '', 11)
        self.multi_cell(0, 5, sanitize_text(text))
        self.ln()

    def add_section_kv(self, key, value):
        self.set_font('helvetica', 'B', 11)
        w = self.get_string_width(sanitize_text(key)) + 2
        self.cell(w, 6, sanitize_text(key))
        self.set_font('helvetica', '', 11)
        self.multi_cell(0, 6, sanitize_text(str(value)))
        self.ln(2)

class FPDFService(PDFGenerator):
    """PDF generation service using FPDF library."""

    def generate(self, case_data: Dict[str, Any]) -> bytes:
        # Custom margins: L/R=25mm, T/B=20mm
        pdf = EvaluationPDF(orientation='P', unit='mm', format='A4')
        pdf.set_margins(20, 20, 20)
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.add_page()
        
        title = case_data.get("title", "Caso Sin Título")
        description = case_data.get("description", "")
        content = case_data.get("content", {})
        skills = case_data.get("evaluation_skills", [])
        
        p_count = case_data.get("participant_count", "-")
        duration = case_data.get("session_duration", "-")
        topic = case_data.get("topic", "-")
        case_objective = content.get("case_objective", "Evaluar el desempeño del equipo.")
        
        # --- SCENARIO PARAMETERS ---
        pdf.set_y(pdf.get_y() + 5) 
        
        pdf.set_fill_color(240, 240, 245)
        pdf.set_font('helvetica', 'B', 12)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 8, sanitize_text("Parámetros del Escenario"), new_x="LMARGIN", new_y="NEXT", fill=True)

        def print_param(label, value, is_multiline=False):
            pdf.set_text_color(0, 51, 102)
            pdf.set_font('helvetica', 'B', 10)
            pdf.cell(50, 6, sanitize_text(label), border=0)
            
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 10)
            
            if is_multiline:
                current_y = pdf.get_y()
                pdf.set_xy(pdf.l_margin + 50, current_y)
                original_margin = pdf.l_margin
                pdf.set_left_margin(original_margin + 50)
                pdf.multi_cell(0, 5, sanitize_text(value))
                pdf.set_left_margin(original_margin)
                pdf.set_x(original_margin)
            else:
                pdf.cell(0, 6, sanitize_text(str(value)), new_x="LMARGIN", new_y="NEXT", border=0)

        # Skills
        clean_skills = [s.value if hasattr(s, 'value') else str(s) for s in skills] 
        print_param("Habilidades a Evaluar:", ", ".join(clean_skills), is_multiline=True)

        # Participants
        if not isinstance(skills, list) or len(clean_skills) < 3: pdf.ln(1)
        print_param("Número de participantes:", f"{p_count} personas")
        
        # Time
        print_param("Tiempo de desarrollo:", f"Aproximadamente {duration} minutos")
        
        # Theme
        print_param("Tema:", str(topic), is_multiline=True)
        
        # Objective and Rules
        pdf.ln(2)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font('helvetica', 'B', 10)
        pdf.cell(0, 6, sanitize_text("Objetivo del Caso:"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font('helvetica', '', 10)
        pdf.multi_cell(0, 5, sanitize_text(case_objective))
        
        pdf.ln(3)
        pdf.set_font('helvetica', 'B', 10)
        pdf.cell(0, 6, sanitize_text("Reglas:"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font('helvetica', '', 10)
        
        rules = [
            "Prohibido el uso de celulares o dispositivos externos no autorizados.",
            "El tiempo es estricto.",
            "Los participantes no pueden abandonar la sala durante la ejecución.",
            "Solo se permite comunicación verbal dentro del equipo."
        ]
        
        for rule in rules:
            pdf.set_x(pdf.l_margin + 5)
            pdf.multi_cell(0, 5, sanitize_text(f"- {rule}"))
            
        pdf.ln(8)

        # --- TITLE ---
        pdf.set_font('helvetica', 'B', 16)
        pdf.multi_cell(0, 10, sanitize_text(f"Caso: {title}"), align='L')
        pdf.ln(5)

        # --- CONTEXT ---
        pdf.chapter_title("Contexto")
        pdf.chapter_body(description)
        
        if "context" in content:
            ctx = content["context"]
            pdf.add_section_kv("Empresa:", ctx.get("company_name", "-"))
            pdf.add_section_kv("Proyecto:", ctx.get("project_name", "-"))
            
        # --- REQUERIMENTS ---
        if "context" in content and content["context"].get("technical_requirements"):
            pdf.chapter_title("Requerimientos Funcionales")
            pdf.set_font('helvetica', '', 10)
            reqs = content["context"]["technical_requirements"]
            for r in reqs:
                pdf.set_x(pdf.l_margin + 5)
                clean_r = r.lstrip("- ").strip()
                pdf.multi_cell(0, 5, sanitize_text(f"{clean_r}"))
                pdf.ln(2)
            pdf.ln(5)

        # --- ROLES ---
        pdf.chapter_title("Fichas de Rol")
        roles = content.get("roles", [])
        
        for i, role in enumerate(roles):
            pdf.set_draw_color(200, 200, 200)
            pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.l_margin, pdf.get_y())
            pdf.ln(3)
            
            role_name = role.get("role_name", "Rol")
            
            pdf.set_font('helvetica', 'B', 11)
            pdf.cell(0, 6, sanitize_text(f"{role_name}"), new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font('helvetica', 'I', 10)
            pdf.multi_cell(0, 5, sanitize_text(f"Perfil: {role.get('public_profile', '')}"))
            
            activities = role.get("activities", [])
            if activities:
                pdf.ln(2)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(0, 5, sanitize_text("Actividades:"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font('helvetica', '', 10)
                for activity in activities:
                    pdf.set_x(pdf.l_margin + 2)
                    pdf.multi_cell(0, 5, sanitize_text(f"- {activity}"))

            tech_skills = role.get('tech_skills', [])
            if tech_skills:
                skills_str = ", ".join(tech_skills) if isinstance(tech_skills, list) else str(tech_skills)
                pdf.ln(2)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(0, 5, sanitize_text("Habilidades Técnicas:"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font('helvetica', '', 10)
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(0, 5, sanitize_text(skills_str))

            private_instruction = role.get('private_instruction', '')
            if private_instruction:
                pdf.ln(2)
                pdf.set_font('helvetica', 'B', 10) 
                pdf.cell(0, 6, sanitize_text("Actitud Secreta:"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font('helvetica', '', 10)
                pdf.multi_cell(0, 5, sanitize_text(private_instruction))

            pdf.ln(3)

        pdf.ln(5)

        # --- TIMELINE ---
        pdf.chapter_title("Intervenciones / Fases")
        timeline = content.get("timeline", [])
        for event in timeline:
            phase = event.get("phase_name", "Fase")
            desc = event.get("description", "")
            duration = event.get("duration_minutes", "")
            goal = event.get("goal", "")
            script = event.get("communication_message", "")
            pressure = event.get("pressure_element", "")
            
            pdf.set_font('helvetica', 'B', 11)
            header_text = f"{phase} ({duration} min)" if duration else phase
            pdf.cell(0, 6, sanitize_text(header_text), new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font('helvetica', '', 10)
            pdf.multi_cell(0, 5, sanitize_text(desc))
            
            if goal:
                pdf.ln(1)
                pdf.set_font('helvetica', 'I', 10)
                pdf.multi_cell(0, 5, sanitize_text(f"Objetivo: {goal}"))

            if pressure:
                pdf.ln(1)
                pdf.set_font('helvetica', '', 9)
                pdf.multi_cell(0, 5, sanitize_text(f"[Presión: {pressure}]"))

            if script:
                pdf.ln(2)
                pdf.set_font('courier', '', 10)
                pdf.multi_cell(0, 5, sanitize_text(f"> \"{script}\""))

            pdf.ln(5)

        # --- GUIDE ---
        pdf.chapter_title("Puntos de Atención Conductual")
        guide = content.get("evaluation_guide", {})
        
        pdf.set_font('helvetica', '', 10)
        for behavior in guide.get("behaviors_to_observe", []):
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(0, 5, sanitize_text(f"- {behavior}"))
        
        pdf.ln(3)
        
        pdf_buffer = io.BytesIO()
        pdf.output(pdf_buffer)
        pdf_buffer.seek(0)
        return pdf_buffer.getvalue()