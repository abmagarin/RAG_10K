# Asistente Financiero RAG - Informes SEC 10-K

Sistema RAG completo para la consulta, extracción de datos y análisis de información financiera procedente de los informes 10-K de la SEC (U.S. Securities and Exchange Commission).

El proyecto cuenta con una arquitectura avanzada basada en **Filtros Dinámicos por Ticker (CIK)**, **Multi-Vector Retrieval (Resúmenes de Tablas mediante LLM)**, **Búsqueda Híbrida (Vectorial con ChromaDB + Exacta con BM25)**, y un **Sistema de Evaluación Automatizado mediante Ragas**.

## Estructura
De acuerdo con el esquema del proyecto, la estructura de directorios es la siguiente:

```text
.
├── src/
│   ├── evaluation/
│   │   ├── resultados/        # Directorio para guardar resultados y métricas
│   │   ├── asker.py           # Generación de respuestas para el dataset de pruebas
│   │   ├── evaluation.py      # Suite de evaluación con Ragas (Faithfulness, Relevancy, etc.)
│   │   └── questions.py       # Utilidad para exportar y auditar chunks desde ChromaDB a CSV/JSON
│   ├── ingestion/
│   │   ├── cik_mapper.py      # Mapeo de símbolos bursátiles (Tickers) a códigos CIK
│   │   └── sec_api.py         # Interfaz con la API de EDGAR SEC para descarga de informes
│   ├── processing/
│   │   ├── html_parser.py     # Limpieza de HTML y extracción de tablas con contexto
│   │   ├── table_extractor.py # Conversión fiel de tablas HTML a formato Markdown
│   │   └── text_chunker.py    # Fragmentación lógica del texto narrativo
│   └── rag/
│       ├── ask.py             # Motor de consulta (Agente financiero LLM + Recuperación Híbrida)
│       ├── summarizer.py      # Generación de resúmenes de tablas (Soporte para OpenAI, Groq, Ollama)
│       └── vectorizer.py      # Configuración de ChromaDB, MultiVectorRetriever y BM25
├── main.py                    # Orquestador del pipeline de ingesta (Descarga -> Procesado -> Vectorización)
├── .env                       # Variables de entorno (claves de API y configuración)
└── .gitignore                 # Archivos ignorados en el repositorio
```

## Requisitos de instalación
### Requisitos previos
+ Python 3.10+
+ Cuentas activas y claves de API para
  - OpenAI API Key (Modelos principales y métricas de evaluación)
  - Groq API Key (Modelos de inferencia rápidos alternativos)
 
### Configuración del entorno
```
# Clonar el repositorio
git clone <https://github.com/abmagarin/RAG_10K.git](https://github.com/abmagarin/RAG_10K.git>
cd <RAG_10K>

# Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar librerías principales
pip install langchain langchain-chroma langchain-openai langchain-groq langchain-huggingface langchain-community ragas beautifulsoup4 pandas requests python-dotenv lxml
```

### Variables de entorno
Crea un archivo .env en la raíz del proyecto con la siguiente configuración obligatoria para poder descargar de la SEC y usar los LLMs:
```
# Identificación requerida por la API de la SEC
SEC_USER_AGENT="Tu Nombre (tu_email@ejemplo.com)"

# Claves de LLMs
OPENAI_API_KEY=tu_openai_api_key
GROQ_API_KEY=tu_groq_api_key
```


## Uso del proyecto
### Ingesta de datos
El pipeline principal se encarga de descargar el último 10-K de una empresa (por defecto AAPL), parsear el HTML, aislar y resumir las tablas en Markdown, y guardar todo en la base de datos vectorial (ChromaDB + LocalStore).
```
python main.py
```

### Consultas al sistema RAG
Para hacer preguntas financieras a los documentos ingeridos, puedes utilizar el script de preguntas que invoca a la función ask_model. Detectará automáticamente de qué empresa estás hablando para aplicar un filtro CIK.
```
python src/rag/ask.py
```
