from fpdf import FPDF
import io
from typing import Dict, Any

def sanitize_text(text: str) -> str:
    """
    Sanitize text to ensure it is Latin-1 compatible for FPDF.
    Replaces common incompatible characters.
    """
    if not text:
        return ""
    
    # Replacements for common "smart" characters and bullets
    replacements = {
        "\u2022": "-",      # Bullet
        "\u2013": "-",      # En dash
        "\u2014": "--",     # Em dash
        "\u2018": "'",      # Left single quote
        "\u2019": "'",      # Right single quote
        "\u201c": '"',      # Left double quote
        "\u201d": '"',      # Right double quote
        "…": "..."          # Ellipsis
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
        
    # Final safety net: ensure latin-1 compatible
    return text.encode('latin-1', 'replace').decode('latin-1')

class EvaluationPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, sanitize_text('Simulación de Caso de Evaluación'), align='C', new_x="LMARGIN", new_y="NEXT")
        self.set_font('helvetica', 'I', 10)
        self.cell(0, 10, sanitize_text('Generado por IA - Confidencial'), align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}/{{nb}}', align='C')

    def chapter_title(self, label):
        self.set_font('helvetica', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 6, sanitize_text(label), new_x="LMARGIN", new_y="NEXT", fill=True)
        self.ln(4)

    def chapter_body(self, text):
        self.set_font('helvetica', '', 11)
        self.multi_cell(0, 5, sanitize_text(text))
        self.ln()

    def add_section_kv(self, key, value):
        self.set_font('helvetica', 'B', 11)
        self.cell(40, 6, sanitize_text(key))
        self.set_font('helvetica', '', 11)
        self.multi_cell(0, 6, sanitize_text(str(value)))
        self.ln(2)

def generate_case_pdf(case_data: Dict[str, Any]) -> bytes:
    """
    Generate a PDF bytes object from the case dictionary.
    """
    pdf = EvaluationPDF()
    pdf.add_page()
    
    # Extract data (logic handles both Pydantic dumps and raw dicts)
    title = case_data.get("title", "Caso Sin Título")
    description = case_data.get("description", "")
    content = case_data.get("content", {})
    
    # 1. Main Info
    pdf.set_font('helvetica', 'B', 16)
    pdf.multi_cell(0, 10, sanitize_text(title), align='C')
    pdf.ln(10)

    pdf.chapter_title("Contexto y Descripción")
    pdf.chapter_body(description)
    
    if "context" in content:
        ctx = content["context"]
        pdf.add_section_kv("Empresa:", ctx.get("company_name", "-"))
        pdf.add_section_kv("Proyecto:", ctx.get("project_name", "-"))
        pdf.ln(5)

    # 2. Key Roles
    pdf.chapter_title("Roles de los Participantes")
    roles = content.get("roles", [])
    for role in roles:
        role_name = role.get("role_name", "Rol")
        pdf.set_font('helvetica', 'B', 11)
        pdf.cell(0, 6, sanitize_text(f"- {role_name}"), new_x="LMARGIN", new_y="NEXT")
        
        pdf.set_font('helvetica', 'I', 10)
        pdf.multi_cell(0, 5, sanitize_text(f"   Perfil: {role.get('public_profile', '')}"))
        pdf.ln(2)

    pdf.ln(5)

    # 3. Timeline / Interventions
    pdf.chapter_title("Línea de Tiempo de la Simulación")
    timeline = content.get("timeline", [])
    for event in timeline:
        phase = event.get("phase_name", "Fase")
        desc = event.get("description", "")
        duration = event.get("duration_minutes", "")
        
        pdf.set_font('helvetica', 'B', 11)
        header_text = f"{phase} ({duration} min)" if duration else phase
        pdf.cell(0, 6, sanitize_text(header_text), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font('helvetica', '', 10)
        pdf.multi_cell(0, 5, sanitize_text(desc))
        pdf.ln(3)

    # 4. Evaluation Guide
    pdf.chapter_title("Guía de Evaluación")
    guide = content.get("evaluation_guide", {})
    
    pdf.set_font('helvetica', 'B', 11)
    pdf.cell(0, 6, sanitize_text("Comportamientos Clave a Observar:"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('helvetica', '', 10)
    
    for behavior in guide.get("behaviors_to_observe", []):
        pdf.multi_cell(0, 5, sanitize_text(f"- {behavior}"))
    
    pdf.ln(3)
    pdf.set_font('helvetica', 'B', 11)
    pdf.cell(0, 6, sanitize_text("Momentos Críticos:"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('helvetica', '', 10)
    
    for moment in guide.get("key_moments", []):
        pdf.multi_cell(0, 5, sanitize_text(f"- {moment}"))

    # Output to buffer
    pdf_buffer = io.BytesIO()
    pdf.output(pdf_buffer)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()