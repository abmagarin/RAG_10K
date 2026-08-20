from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import src.rag.summarizer as sum
import src.rag.vectorizer as vec
import src.ingestion.cik_mapper as ing

def detectar_filtro_empresa(pregunta, llm):
    """
    Analiza la pregunta del usuario y devuelve un filtro de metadatos 
    si detecta de qué empresa se está hablando.
    """
    plantilla_extractor = """
    Eres un asistente de extracción de datos. Tu único trabajo es leer la pregunta del usuario y extraer el Ticker (símbolo bursátil) de la empresa mencionada.
    Ejemplos:
    - "Dime las ventas de Apple" -> AAPL
    - "¿Cuáles son los ingresos de Microsoft?" -> MSFT
    - "¿Qué servicios de pago tienen?" -> NINGUNO
    
    Responde ÚNICAMENTE con el Ticker en mayúsculas o la palabra NINGUNO. No escribas nada más.
    
    Pregunta del usuario: {pregunta}
    """
    extractor = ChatPromptTemplate.from_template(plantilla_extractor) | llm | StrOutputParser()
    ticker_detectado = extractor.invoke({"pregunta": pregunta}).strip().upper()
    
    print(f"\n Empresa detectada: {ticker_detectado}")

    if ticker_detectado != "NINGUNO":
        try:
            cik_objetivo = ing.obtener_cik_desde_ticker(ticker_detectado)
            print(f"Filtro estricto preparado para CIK: {cik_objetivo}")
            return {"cik": str(cik_objetivo)}
        except Exception as e:
            print(f"Error al buscar CIK para {ticker_detectado}: {e}. Se buscará sin filtros.")
            return None
            
    return None

def ask_model(pregunta = "¿Cuales han sido los mayores retos de apple este 2025?"):
    llm = sum.inicializar_llm_openai()
    filtro_dinamico = detectar_filtro_empresa(pregunta, llm)

    retriever = vec.inicializar_retriever(filtro_metadatos=filtro_dinamico)

    plantilla = """
    Eres un analista financiero experto analizando un informe 10-K.
    Usa ESTRICTAMENTE los siguientes fragmentos de contexto (que pueden incluir tablas en formato Markdown y texto) para responder a la pregunta del usuario, pero NUNCA inventes datos que no vienen en el contexto dado.
    No incluyas en la respuesta ningún dato que no hayas extraido del contexto recuperado.
    Si la respuesta no está en el contexto, di claramente "No tengo suficiente información en el documento para responder a esto".
    Ignora fragmentos de otras empresas.
    Responde de forma breve, cuenta solo lo estrictamente necesario.

    Contexto recuperado:
    {context}

    Pregunta del usuario: {question}

    Respuesta financiera detallada:
    """
    prompt = ChatPromptTemplate.from_template(plantilla)

    def formatear_documentos(docs):
        textos_formateados = []
        for i, doc in enumerate(docs):
            fuente = doc.metadata.get("source", "Documento Desconocido")
            cik = doc.metadata.get("cik", "Desconocido")
            
            bloque = f"--- FRAGMENTO {i+1} ---\nArchivo de origen: {fuente} | CIK: {cik}\nContenido:\n{doc.page_content}"
            textos_formateados.append(bloque)
            
        return "\n\n---\n\n".join(textos_formateados)

    documentos_recuperados = retriever.invoke(pregunta)
    
    docs_unicos = []
    contenidos_vistos = set()

    for doc in documentos_recuperados:
        if doc.page_content not in contenidos_vistos:
            contenidos_vistos.add(doc.page_content)
            docs_unicos.append(doc)

    documentos_recuperados = docs_unicos

    cadena_generacion = prompt | llm | StrOutputParser()
    
    respuesta = cadena_generacion.invoke({
        "context": formatear_documentos(documentos_recuperados),
        "question": pregunta
    })

    resultado = {
        "respuesta": respuesta,
        "contexto": [doc.page_content for doc in documentos_recuperados] 
    }

    chunks = [doc.page_content for doc in documentos_recuperados]

    print(f"\n" + "="*50)
    print(f"PREGUNTA: {pregunta}")
    print(f"TOTAL CHUNKS RECUPERADOS: {len(chunks)}")
    print("-"*50)

    for i, text in enumerate(chunks):
        resumen = text.replace('\n', ' ') 
        print(f"Chunk {i+1}: {resumen}...\n")
    print("RESPUESTA: ")
    print(f"{respuesta}\n")
    print("="*50 + "\n")

    return resultado

ask_model("Analyzing Apple's physical assets at the end of fiscal year 2025, what specific category of 'Property, Plant and Equipment' received the most investment, and what was the exact total depreciation expense during that same fiscal year?")