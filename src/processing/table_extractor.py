from bs4 import BeautifulSoup

def html_table_to_markdown(tabla_bs4):
    """
    Convierte un <table> de BeautifulSoup a Markdown.
    """
    filas_markdown = []
    filas_html = tabla_bs4.find_all('tr')
    separador_agregado = False
    
    for fila in filas_html:
        celdas = fila.find_all(['th', 'td'])
        textos_celdas = [celda.get_text(strip=True) for celda in celdas]
        
        if not any(textos_celdas):
            continue
            
        fila_md = "| " + " | ".join(textos_celdas) + " |"
        filas_markdown.append(fila_md)
        
        if not separador_agregado:
            separador = "|" + "|".join(["---"] * len(textos_celdas)) + "|"
            filas_markdown.append(separador)
            separador_agregado = True
            
    return "\n".join(filas_markdown)

def procesar_todas_las_tablas(lista_tablas_bs4):
    """
    Extrae el Markdown SIN FILTRAR NADA para no romper los índices.
    """
    tablas_md = []
    for tabla in lista_tablas_bs4:
        md = html_table_to_markdown(tabla)
        tablas_md.append(md) 
            
    return tablas_md