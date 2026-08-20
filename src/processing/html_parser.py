from bs4 import BeautifulSoup

def limpiar_html_sec(html_crudo, limite_caracteres_contexto=200):
    """
    Parsea y limpia el código HTML bruto de un informe de la SEC.
    Extrae las tablas junto con un fragmento del texto narrativo previo y posterior 
    para conservar su contexto semántico.
    
    Retorna:
    Un diccionario con:
    - "texto": (str) El texto plano del informe, excluyendo el contenido de las tablas.
    - "tablas": (list) Lista de diccionarios con la estructura:
        {
            "contexto_previo": str,
            "tabla_html": Tag (objeto BeautifulSoup),
            "contexto_posterior": str
        }
    """

    sopa = BeautifulSoup(html_crudo, 'lxml')

    etiquetas_basura = ['style', 'script', 'head', 'meta', 'svg', 'iframe', 'font']
    for etiqueta in etiquetas_basura:
        for elemento in sopa.find_all(etiqueta):
            elemento.decompose()

    for etiqueta in sopa.find_all(True):
        if etiqueta.attrs:
            etiqueta.attrs = {} 

    def extraer_texto_cercano(nodo_tabla, direccion='prev', limite=200):
        textos = []
        longitud = 0
        
        if direccion == 'prev':
            iterador = nodo_tabla.previous_elements
            descendientes = set() 
        else:
            iterador = nodo_tabla.next_elements
            descendientes = set(nodo_tabla.descendants) 
            
        for elemento in iterador:
            if elemento in descendientes:
                continue
            
            if isinstance(elemento, str): 
                texto = elemento.strip()
                if texto:
                    textos.append(texto)
                    longitud += len(texto)
                    if longitud >= limite:
                        break
                        
        if direccion == 'prev':
            textos.reverse() 
            
        return " ".join(textos)

    tablas_extraidas = []
    
    for tabla in sopa.find_all('table'):
        texto_previo = extraer_texto_cercano(tabla, direccion='prev', limite=limite_caracteres_contexto)
        texto_posterior = extraer_texto_cercano(tabla, direccion='next', limite=limite_caracteres_contexto)
        
        tabla_arrancada = tabla.extract()
        
        tablas_extraidas.append({
            "contexto_previo": texto_previo,
            "tabla_html": tabla_arrancada,
            "contexto_posterior": texto_posterior
        })

    texto_narrativo_limpio = sopa.get_text(separator='\n\n', strip=True)

    return {
        "texto": texto_narrativo_limpio,
        "tablas": tablas_extraidas
    }