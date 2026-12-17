from ollama import AsyncClient
import os

OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://localhost:11434')

TIMEOUT_SECONDS = os.environ.get('TIMEOUT_SECONDS', 60.0)
TIMEOUT_SECONDS_EMB = os.environ.get('TIMEOUT_SECONDS_EMB', 10.0)

LLM_MODEL = os.environ.get('LLM_MODEL', 'qwen2.5:coder')
LLM_MODEL_EMB = os.environ.get('LLM_MODEL_EMB', 'nomic-embed-text')

client = AsyncClient(host=OLLAMA_URL, timeout=float(TIMEOUT_SECONDS))
emb_client = AsyncClient(host=OLLAMA_URL, timeout=float(TIMEOUT_SECONDS_EMB))