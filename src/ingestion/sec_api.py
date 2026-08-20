import requests
import time
import os
from dotenv import load_dotenv

load_dotenv()

SEC_USER_AGENT = os.getenv("SEC_USER_AGENT")

headers = {
    "User-Agent": SEC_USER_AGENT
}

def obtener_ultimos_10k(cik_10_digitos, cantidad=3):
    """
    Busca en el historial de la SEC y devuelve los metadatos de los últimos 'n' informes 10-K.

    Output:
        Devuelve un diccionario con 
            accession_number
            primary_document
    """
    url = f"https://data.sec.gov/submissions/CIK{cik_10_digitos}.json"
    respuesta = requests.get(url, headers=headers)
    
    if respuesta.status_code != 200:
        print(f"Error al conectar con la SEC: {respuesta.status_code}")
        return []

    datos = respuesta.json()
    archivos_recientes = datos["filings"]["recent"]
    
    lista_10k_encontrados = []
    
    for form, acc_num, doc in zip(archivos_recientes["form"], 
                                  archivos_recientes["accessionNumber"], 
                                  archivos_recientes["primaryDocument"]):
        
        if form == "10-K":
            lista_10k_encontrados.append({
                "accession_number": acc_num,
                "primary_document": doc
            })
            
            if len(lista_10k_encontrados) == cantidad:
                break
                
    return lista_10k_encontrados


def descargar_html_sec(cik_10_digitos, accession_number, primary_document):
    """
    Construye la URL dinámica de los archivos de EDGAR y descarga el HTML bruto.
    """
    cik_sin_ceros = str(int(cik_10_digitos))
    
    acc_sin_guiones = accession_number.replace("-", "")
    
    url = f"https://www.sec.gov/Archives/edgar/data/{cik_sin_ceros}/{acc_sin_guiones}/{primary_document}"
    
    time.sleep(0.1) 
    
    respuesta = requests.get(url, headers=headers)
    
    if respuesta.status_code == 200:
        return respuesta.text
    else:
        print(f"Error descargando el archivo {primary_document}: {respuesta.status_code}")
        return None

if __name__ == "__main__":
    cik_prueba = "0000320193"
    
    print(f"Buscando los últimos 2 reportes 10-K para el CIK {cik_prueba}...")
    reportes = obtener_ultimos_10k(cik_prueba, cantidad=2)
    
    for reporte in reportes:
        acc_num = reporte["accession_number"]
        doc = reporte["primary_document"]
        print(f"\nEncontrado 10-K: {acc_num} | Archivo: {doc}")
        
        print("Descargando HTML...")
        html_crudo = descargar_html_sec(cik_prueba, acc_num, doc)
        
        if html_crudo:
            print("¡Descarga exitosa! Muestra del contenido:")
            print(html_crudo[:500] + "\n...[truncado]...")