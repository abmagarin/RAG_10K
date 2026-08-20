import src.ingestion.cik_mapper as ing
import src.ingestion.sec_api as api
import src.processing.html_parser as par
import src.processing.table_extractor as tex
import src.processing.text_chunker as chu

import src.rag.summarizer as summarizer
import src.rag.vectorizer as vec

def main():
    cik = ing.obtener_cik_desde_ticker("AAPL")
    print(f"Hemos extraido el cik {cik}")

    informes_bruto = api.obtener_ultimos_10k(cik, 1)

    for informe in informes_bruto:
        acc_num = informe["accession_number"]
        doc = informe["primary_document"]
        print(f"\n--- Procesando 10-K: {acc_num} ---")

        # 1. DESCARGA
        html_crudo = api.descargar_html_sec(cik, acc_num, doc)
        
        # 2. LIMPIEZA
        html_limpio = par.limpiar_html_sec(html_crudo)
        lista_tablas_con_contexto = html_limpio["tablas"]
        texto = html_limpio["texto"]

        # 3. EXTRACCIÓN DE TABLAS
        etiquetas_html_crudas = [item["tabla_html"] for item in lista_tablas_con_contexto]
        tablas_markdown_brutas = tex.procesar_todas_las_tablas(etiquetas_html_crudas)
        
        tablas_markdown_validas = []
        lista_contextos_validos = []
        
        for i, md in enumerate(tablas_markdown_brutas):
            if md.strip():
                tablas_markdown_validas.append(md)
                lista_contextos_validos.append(lista_tablas_con_contexto[i])
        
        print(f"\n[INFO] Se encontraron {len(etiquetas_html_crudas)} tablas HTML. Se conservaron {len(tablas_markdown_validas)} tablas financieras válidas.")

        # 4. CHUNKING
        chunks_texto = chu.trocear_texto(texto,1000,200)

        # 5. RESÚMENES CON LLM
        print("\nGenerando resúmenes de TODAS las tablas con LLM...")
        tablas_resumidas = summarizer.generar_resumenes_de_tablas(tablas_markdown_validas, lista_contextos_validos)        

        # 6. INYECCIÓN EN BASE DE DATOS
        metadata_origen = {
            "cik": cik,
            "accession_number": acc_num,
            "source": doc
        }

        retriever = vec.inicializar_retriever_ingesta()
        print("\nInyectando Chunks y Tablas en ChromaDB...")
        vec.inyectar_datos(
            retriever, 
            chunks_texto, 
            tablas_markdown_validas,
            lista_contextos_validos,
            tablas_resumidas, 
            metadata_origen
        )        
        print("¡Inyección completada con éxito!")

if __name__ == "__main__":
    main()
