import json
import os
import pandas as pd
from src.rag.vectorizer import inicializar_retriever_ingesta

def exportar_chunks_a_fichero(fichero_salida="chunks_exportados.json"):
    """
    Recupera los datos almacenados en el VectorStore y DocStore
    y los guarda en un archivo estructurado.
    """
    retriever = inicializar_retriever_ingesta()
    
    # 1. Obtener todos los documentos del vectorstore (Chroma)
    print("Obteniendo documentos desde ChromaDB...")
    vectorstore = retriever.vectorstore
    
    # En ChromaDB podemos acceder directamente a los datos crudos
    datos_chroma = vectorstore._collection.get()
    
    documentos_busqueda = datos_chroma.get("documents", [])
    metadatos_busqueda = datos_chroma.get("metadatas", [])
    
    export_data = []
    id_key = retriever.id_key
    
    print(f"Se encontraron {len(documentos_busqueda)} chunks indexados en el VectorStore.")

    for idx, (content, meta) in enumerate(zip(documentos_busqueda, metadatos_busqueda)):
        doc_id = meta.get(id_key)
        
        # 2. Intentar obtener el documento completo del docstore usando el ID relacionado
        doc_original = None
        if doc_id:
            try:
                # El docstore guarda instancias de Document de LangChain
                doc_obj = retriever.docstore.mget([doc_id])[0]
                if doc_obj:
                    doc_original = doc_obj.page_content
            except Exception as e:
                doc_original = None

        registro = {
            "chunk_index": idx + 1,
            "cik": meta.get("cik"),
            "accession_number": meta.get("accession_number"),
            "source": meta.get("source"),
            "doc_id": doc_id,
            "contenido_busqueda_vectorial": content, # El texto o resumen que busca Chroma
            "contenido_original_docstore": doc_original or content # La tabla/texto original recuperada
        }
        export_data.append(registro)

    # 3. Guardar en JSON
    with open(fichero_salida, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=4)

    print(f" Exportación completada con éxito. Guardado en '{fichero_salida}'.")

    # 4. (Opcional) Exportar también a un CSV o Excel para revisar en Excel
    df = pd.DataFrame(export_data)
    df.to_csv("chunks_exportados.csv", index=False, encoding="utf-8-sig")
    print(" Guardado también como 'chunks_exportados.csv'.")

if __name__ == "__main__":
    exportar_chunks_a_fichero()