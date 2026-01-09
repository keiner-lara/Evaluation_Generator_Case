import numpy as np
from sqlalchemy import create_engine, text

DB_URL = "postgresql://postgres:postgres@db:5432/belabs_cases"
engine = create_engine(DB_URL)

def get_mock_embedding():
    # Simulamos el vector de una consulta del usuario [cite: 2026-01-08]
    return np.random.uniform(-1, 1, 1536).tolist()

def search_knowledge(query_text, limit=3):
    print(f"🔍 Buscando información para: '{query_text}'...")
    query_vector = get_mock_embedding()

    # Consulta usando similitud de coseno (1 - distancia = similitud)
    search_query = text("""
        SELECT ks.file_name, ke.content, 1 - (ke.embedding <=> :v) as similarity
        FROM knowledge_embeddings ke
        JOIN knowledge_sources ks ON ke.source_id = ks.id
        ORDER BY ke.embedding <=> :v
        LIMIT :limit;
    """)

    with engine.connect() as conn:
        results = conn.execute(search_query, {"v": str(query_vector), "limit": limit})
        
        print("\n--- RESULTADOS ENCONTRADOS ---")
        for i, row in enumerate(results, 1):
            print(f"Resultado #{i} | Fuente: {row.file_name} | Similitud: {row.similarity:.4f}")
            print(f"Contenido: {row.content[:150]}...\n")
            print("-" * 30)

if __name__ == "__main__":
    # Prueba una búsqueda
    search_knowledge("¿Cómo mejorar la comunicación asertiva?")