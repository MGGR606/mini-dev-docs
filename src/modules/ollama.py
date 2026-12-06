from ollama import AsyncClient
import os
from src.modules.exceptions import ollama_errors_handler
import logging
import asyncio

logger = logging.getLogger(__name__)

LLM_MODEL = os.environ.get('LLM_MODEL', 'qwen2.5:coder')
OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://localhost:11434')
TIMEOUT_SECONDS_EMB = os.environ.get('TIMEOUT_SECONDS_EMB', 10.0)

system_prompt = {'role': 'system', 'content': 'pass'}

async def send_message(history: list):
    client = AsyncClient(host=OLLAMA_URL)
    
    history = [system_prompt] + history
    
    try:
        resp = await client.chat(messages=history, model=LLM_MODEL)
        
        print(resp.message)
        return resp.message.content
    except Exception as e:
        print(e)

@ollama_errors_handler
async def embed_txt(target: list[str]):
    client = AsyncClient(host=OLLAMA_URL, timeout=float(TIMEOUT_SECONDS_EMB))

    tasks = [
        client.embeddings(prompt=text, model='nomic-embed-text')
        for text in target
    ]

    resp = await asyncio.gather(*tasks)

    vectors = [res.embedding for res in resp]
    print(vectors[0][:10])

    return vectors

@ollama_errors_handler
async def query_embed(query: str):
    logger.info('Начинаю векторизацию запроса...')
    client = AsyncClient(host=OLLAMA_URL, timeout=float(TIMEOUT_SECONDS_EMB))
    
    resp = await client.embeddings(prompt=query, model='nomic-embed-text')
    logger.info('Векторизация прошла успешно!')
    
    return resp.embedding