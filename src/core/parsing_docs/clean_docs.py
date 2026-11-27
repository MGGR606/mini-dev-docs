import re
from langchain_core.documents import Document

def clean_fastapi_docs(text: str) -> str:
    text = re.sub(r'```mermaid.*?```', '', text, flags=re.DOTALL)
    text = re.sub(r'style\s+\w+\s+fill:[^\n]+', '', text)
    text = re.sub(r'direction\s+(?:TB|BT|RL|LR)', '', text)
    text = re.sub(r'subgraph\s+"[^"]+"', '', text)
    text = re.sub(r'end\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\{[^}]*#[^}]*\}', '', text)
    text = re.sub(r'\{\*.*?\*\}', '', text, flags=re.DOTALL)
    text = re.sub(r'///.*?(?:\|.*?)?\n', '', text)
    text = text.replace('///', '')
    text = re.sub(r'<div[^>]*>.*?</div>', '', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'(\*\*|__)', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
        
    return text.strip()