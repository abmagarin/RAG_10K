print("HOlA!")
from langchain_text_splitters import RecursiveCharacterTextSplitter
print("pasó!")

def trocear_texto(texto_completo, chunk_size=1000, chunk_overlap=200):
    """
    Toma el texto limpio de la SEC y lo divide en fragmentos lógicos.
    """
    
    text_splitter = RecursiveCharacterTextSplitter(
        separators=["\n\n", "\n", ".", " ", ""],
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        is_separator_regex=False,
    )

    trozos = text_splitter.create_documents([texto_completo])
    
    lista_textos = [trozo.page_content for trozo in trozos]
    
    return lista_textos