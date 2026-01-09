import os
import numpy as np
from docx import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy import create_engine, text

# Configuración de conexión interna de Docker
DB_URL = "postgresql://postgres:postgres@db:5432/belabs_cases"
engine = create_engine(DB_URL) 

def get_mock_embedding():
    # MOCK: Genera 1536 números aleatorios para evitar gasto de tokens [cite: 2026-01-08]
    return np.random.uniform(-1, 1, 1536).tolist()

def ingest_documents():
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs_folder = "./Data_ingestion" 
    
    if not os.path.exists(docs_folder):
        print(f"❌ Error: La carpeta {docs_folder} no existe.")
        return

    with engine.connect() as conn:
        # --- MANEJO DE DUPLICADOS ---
        # Borra fuentes y embeddings previos para empezar desde cero
        print("🧹 Limpiando base de datos para evitar duplicados...")
        conn.execute(text("TRUNCATE TABLE knowledge_sources RESTART IDENTITY CASCADE;"))
        
        for file_name in os.listdir(docs_folder):
            if file_name.endswith(".docx"):
                print(f"--- Procesando: {file_name} ---")
                try:
                    doc = Document(os.path.join(docs_folder, file_name))
                    full_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
                    
                    res = conn.execute(
                        text("INSERT INTO knowledge_sources (file_name) VALUES (:name) RETURNING id"),
                        {"name": file_name}
                    )
                    source_id = res.fetchone()[0]
                    
                    chunks = text_splitter.split_text(full_text)
                    print(f"   -> Creados {len(chunks)} fragmentos.")

                    for chunk in chunks:
                        conn.execute(
                            text("INSERT INTO knowledge_embeddings (source_id, content, embedding) VALUES (:sid, :content, :v)"),
                            {
                                "sid": source_id,
                                "content": chunk,
                                "v": get_mock_embedding()
                            }
                        )
                    print(f"   -> ✅ {file_name} guardado.")
                except Exception as e:
                    print(f"   -> ❌ Error procesando {file_name}: {e}")

        conn.commit()
        print("\n🚀 ¡Ingesta completada y base de datos saneada!")

if __name__ == "__main__":
    ingest_documents()