import numpy as np
from docx import Document
# Aquí simulamos la creación de un vector de 1536 dimensiones (como OpenAI)
def get_mock_embedding():
    return np.random.uniform(-1, 1, 1536).tolist()

def process_word_docs(file_path):
    doc = Document(file_path)
    full_text = [para.text for para in doc.paragraphs if para.text.strip()]
    
    # Por ahora, unimos todo y simulamos fragmentos
    # En el siguiente paso usaremos un TextSplitter real
    print(f"Procesando {file_path}... Encontrados {len(full_text)} párrafos.")
    return full_text

# Este sería el flujo que usarías en tu tarea
mock_vector = get_mock_embedding()
print(f"Vector generado exitosamente (Longitud: {len(mock_vector)})")