import requests

def obtener_cik_desde_ticker(ticker_objetivo):
    url = "https://www.sec.gov/files/company_tickers.json"
    headers = {
        "User-Agent": "Alberto (abmagarin04@gmail.com)" 
    }

    respuesta = requests.get(url, headers=headers)
    datos = respuesta.json()

    ticker_objetivo = ticker_objetivo.upper() 
    
    for clave, datos_empresa in datos.items():
        if datos_empresa["ticker"] == ticker_objetivo:
            cik_crudo = str(datos_empresa["cik_str"])
            
            cik_formateado = cik_crudo.zfill(10) 
            
            return cik_formateado
    
    return None