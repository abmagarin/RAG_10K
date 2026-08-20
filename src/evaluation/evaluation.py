import json
import os
from dotenv import load_dotenv

load_dotenv()

import src.rag.summarizer as sum
from datasets import Dataset
from ragas import evaluate

from langchain_huggingface import HuggingFaceEmbeddings

from ragas.metrics import Faithfulness, ContextPrecision, ContextRecall, AnswerRelevancy

from ragas.run_config import RunConfig
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

configuracion_paciente = RunConfig(
    max_workers=1, 
    max_retries=5,
    timeout=120,
    max_wait=60
)

archivo_entrada = "respuestas_filtro2.json"

print(f"Cargando respuestas guardadas desde '{archivo_entrada}'...")
with open(archivo_entrada, "r", encoding="utf-8") as f:
    datos_cargados = json.load(f)

dataset = Dataset.from_dict(datos_cargados)

llm = sum.inicializar_llm_openai()
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

evaluator_llm = LangchainLLMWrapper(llm)
evaluator_embeddings = LangchainEmbeddingsWrapper(embeddings)

print("Iniciando evaluación con Ragas... (Ignora los warnings que aparezcan abajo)")

result = evaluate(
    dataset=dataset,
    metrics=[Faithfulness(), ContextPrecision(), ContextRecall(), AnswerRelevancy()],
    llm=evaluator_llm,
    embeddings=evaluator_embeddings,
    run_config=configuracion_paciente
)

print("\n--- RESULTADOS ---")
print(result)