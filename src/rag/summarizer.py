import time
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from groq import RateLimitError

load_dotenv()

def inicializar_llm():
    """
    Conecta con el motor de Groq.
    """
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="openai/gpt-oss-120b", 
        temperature=0.1
    )
    return llm

def inicializar_llm_local():
    """
    Conecta con el motor local de Ollama usando Llama 3.1.
    """
    llm = ChatOllama(
        model="llama3.1", 
        temperature=0.1,
        request_timeout=360.0  # Incrementamos el timeout porque la CPU puede tardar en responder
    )
    return llm

def inicializar_llm_gemini():
    """
    Conecta con el motor de Google Gemini usando la API.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        temperature=0.1,
        n=1,
        api_key=os.getenv("GEMINI_KEY"),
        max_retries=2,
        timeout=120
    )
    return llm

def inicializar_llm_openai():
    """
    Conecta con el motor de OpenAI usando el modelo gpt-4o-mini.
    """
    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="gpt-4o-mini", 
        temperature=0.1,
        max_retries=2, 
        timeout=120
    )
    return llm

def generar_resumenes_de_tablas(lista_tablas_markdown, lista_contextos):
    """
    Recibe la lista de tablas en Markdown y sus contextos.
    Usa Groq para generar un resumen, implementando esperas 
    para evitar errores de límite de tasa (Error 429).
    """
    llm = inicializar_llm_openai()
    resumenes = []
    
    plantilla = """
    You are an expert financial analyst. 
    Your task is to read the following table extracted from an SEC 10-K report and write a highly detailed, keyword-rich summary to serve as a search index.
    Use the preceding and following context to understand the overall purpose of the table.

    CRITICAL RULES FOR EXTRACTION:
    0. TABLE TITLE: You MUST start the summary with the exact official title of the table (e.g., 'Consolidated Statements of Comprehensive Income', 'Consolidated Balance Sheets', etc.).
    1. EXACT MATCHING: You MUST explicitly include the exact English names of the main columns (e.g., specific years) and the most important row headers or line items.
    2. HIERARCHY & CATEGORIES: If the table is divided into sections (e.g., Operating, Investing, Financing activities), mention those specific section names.
    3. DATA POINTS: Include the numerical values for the most recent year for the primary totals, subtotals, and ANY supplemental disclosures located at the bottom of the table.
    4. NO METADATA: Do not mention that this is a Markdown table or an HTML extract. Get straight to the financial facts.

    PRECEDING CONTEXT:
    {contexto_previo}

    TABLE:
    {tabla_actual}

    FOLLOWING CONTEXT:
    {contexto_posterior}

    FINANCIAL SUMMARY:
    """

    prompt = PromptTemplate(
        input_variables=["contexto_previo", "tabla_actual", "contexto_posterior"],
        template=plantilla
    )

    cadena = prompt | llm
    total_tablas = len(lista_tablas_markdown)
    
    for i, (tabla, dict_contexto) in enumerate(zip(lista_tablas_markdown, lista_contextos)):
        print(f"  > Procesando tabla {i+1}/{total_tablas}...", end=" ", flush=True)
        
        exito = False
        intentos = 0
        max_intentos = 3

        while not exito and intentos < max_intentos:
            try:
                respuesta = cadena.invoke({
                    "contexto_previo": dict_contexto.get("contexto_previo", ""),
                    "tabla_actual": tabla,
                    "contexto_posterior": dict_contexto.get("contexto_posterior", "")
                })
                
                resumen_texto = respuesta.content
                resumenes.append(resumen_texto)
                print("✓ Completado.")
                exito = True
                
                time.sleep(2) 

            except RateLimitError as e:
                intentos += 1
                tiempo_espera = 15 * intentos
                print(f"\n    [!] Límite de tasa alcanzado. Esperando {tiempo_espera} segundos antes de reintentar (Intento {intentos}/{max_intentos})...")
                time.sleep(tiempo_espera)
            except Exception as e:
                print(f"\n    [X] Error inesperado: {e}")
                resumenes.append("Error en la generación del resumen.")
                exito = True
                
        if not exito:
            print("\n    [X] Se superó el límite de intentos para esta tabla. Se guarda un resumen vacío.")
            resumenes.append("No se pudo generar el resumen debido a límites de la API.")

    return resumenes