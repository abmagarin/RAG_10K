import uuid
from langchain_chroma import Chroma
from langchain_classic.retrievers.multi_vector import MultiVectorRetriever
from langchain_classic.retrievers.ensemble import EnsembleRetriever
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.storage import LocalFileStore
from langchain_community.retrievers import BM25Retriever


def inicializar_retriever(ruta_db="./data/vector_db", filtro_metadatos=None):
    """
    Crea el ecosistema de búsqueda: La base de datos vectorial (Chroma) 
    y el almacén de documentos crudos.
    """

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")   
    
    vectorstore = Chroma(
        collection_name = "sec_10k_financiero",
        embedding_function = embeddings,
        persist_directory = ruta_db
    )

    store = LocalFileStore("./data/almacen_contenido_crudo")
    
    id_key = "doc_id"

    opciones_busqueda = {"k": 4}

    if filtro_metadatos:
        opciones_busqueda["filter"] = filtro_metadatos

    retriever_vectorial = MultiVectorRetriever(
        vectorstore=vectorstore,
        byte_store=store,
        id_key=id_key,
        search_kwargs=opciones_busqueda
    )

    try:
        todas_las_claves = list(retriever_vectorial.docstore.yield_keys())
        todos_los_documentos = retriever_vectorial.docstore.mget(todas_las_claves)
        
        docs_validos = [doc for doc in todos_los_documentos if doc is not None]

        if filtro_metadatos and "cik" in filtro_metadatos:
            cik_objetivo = filtro_metadatos["cik"]
            docs_validos = [doc for doc in docs_validos if doc.metadata.get("cik") == cik_objetivo]

        if not docs_validos:
            return retriever_vectorial

        retriever_keywords = BM25Retriever.from_documents(
            docs_validos,
            bm25_params={"b": 0.1, "k1": 1.5}
        )        
        retriever_keywords.k = 3

        retriever_hibrido = EnsembleRetriever(
            retrievers=[retriever_vectorial, retriever_keywords],
            weights=[0.5, 0.5]
        )

        return retriever_hibrido

    except Exception as e:
        print(f"\nNo se pudo inicializar BM25 ({e}). Usando solo búsqueda vectorial.")
        return retriever_vectorial
    
def inicializar_retriever_ingesta(ruta_db="./data/vector_db"):
    """
    Crea el ecosistema base: VectorStore y DocStore.
    Se usa exclusivamente para inyectar y guardar datos nuevos.
    """
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")   
    
    vectorstore = Chroma(
        collection_name = "sec_10k_financiero",
        embedding_function = embeddings,
        persist_directory = ruta_db
    )

    store = LocalFileStore("./data/almacen_contenido_crudo")
    
    retriever_base = MultiVectorRetriever(
        vectorstore=vectorstore,
        byte_store=store,
        id_key="doc_id"
    )

    return retriever_base

def inyectar_datos(retriever, chunks_texto, tablas_markdown, lista_contextos, resumenes_tablas, metadata_origen):
    """
    Toma los datos limpios y los inyecta en el sistema usando IDs únicos.
    Guarda los resúmenes en la base de datos vectorial para la búsqueda, 
    y guarda la tabla junto con su contexto narrativo en el almacén de documentos.
    """
    id_key = retriever.id_key
    
    # ---------------------------------------------------------
    # 1. INYECCIÓN DE TABLAS (Vectores: Resumen -> Docs: Tabla+Contexto)
    # ---------------------------------------------------------
    doc_ids_tablas = [str(uuid.uuid4()) for _ in tablas_markdown]
    
    resumenes_docs = []
    docs_originales_tablas = []
    
    for i, resumen in enumerate(resumenes_tablas):
        
        resumen_doc = Document(
            page_content=resumen, 
            metadata={
                **metadata_origen, 
                id_key: doc_ids_tablas[i]
            }
        )
        resumenes_docs.append(resumen_doc)
        
        contexto_prev = lista_contextos[i]["contexto_previo"]
        contexto_post = lista_contextos[i]["contexto_posterior"]
        tabla_md = tablas_markdown[i]
        
        mega_chunk_content = f"TABLA\n{contexto_prev}\n\n{tabla_md}\n\n{contexto_post}"       

        doc_original = Document(
            page_content=mega_chunk_content,
            metadata=metadata_origen
        )
        docs_originales_tablas.append(doc_original)

    if resumenes_docs:
        retriever.vectorstore.add_documents(resumenes_docs)
        retriever.docstore.mset(list(zip(doc_ids_tablas, docs_originales_tablas)))

    # ---------------------------------------------------------
    # 2. INYECCIÓN DE TEXTOS NARRATIVOS (Vectores -> Docs)
    # ---------------------------------------------------------
    doc_ids_textos = [str(uuid.uuid4()) for _ in chunks_texto]

    documentos_texto_busqueda = []
    documentos_texto_originales = []
    
    for i, chunk in enumerate(chunks_texto):
        chunk_con_prefijo = f"TEXTO\n{chunk}"
        meta_busqueda = {id_key: doc_ids_textos[i], **metadata_origen}
        documentos_texto_busqueda.append(Document(page_content=chunk, metadata=meta_busqueda))
        
        documentos_texto_originales.append(Document(page_content=chunk_con_prefijo, metadata=metadata_origen))
    
    if documentos_texto_busqueda:
        retriever.vectorstore.add_documents(documentos_texto_busqueda)
        retriever.docstore.mset(list(zip(doc_ids_textos, documentos_texto_originales)))

    print(f"Inyección completada. Todos los chunks han sido etiquetados con: {metadata_origen}")