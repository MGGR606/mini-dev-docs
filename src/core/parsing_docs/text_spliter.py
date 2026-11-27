from langchain_text_splitters import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
from langchain_core.documents import Document

def split_text(text: str, file_path: str) -> list[Document]:
    md_spliter = MarkdownHeaderTextSplitter(headers_to_split_on=[('#', 'H1'), ('##', 'H2'), ('###', 'H3')])
    docs_with_headers = md_spliter.split_text(text)
    
    text_spliter = RecursiveCharacterTextSplitter(chunk_size=1200,
                                                  chunk_overlap=150,
                                                  separators=["\n\n", "\n", " ", ""]
                                                  )
    chunks = text_spliter.split_documents(docs_with_headers)
    
    for chunk in chunks:
        existing_headers = [k for k in ["H1", "H2", "H3"] if k in chunk.metadata]
        
        if existing_headers:
            last_header_key = existing_headers[-1] 
            last_header_value = chunk.metadata[last_header_key]
            
            for k in existing_headers:
                del chunk.metadata[k]
            
            chunk.metadata['header'] = last_header_value
        else:
            chunk.metadata['header'] = "Без заголовка"
        
        chunk.metadata['file_path'] = file_path
    
    return chunks