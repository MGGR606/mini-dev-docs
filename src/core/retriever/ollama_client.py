from src.modules.ollama_config import client, emb_client
from src.modules.exceptions import ollama_errors_handler
from src.modules.ollama_config import LLM_MODEL
from src.modules.ollama_config import LLM_MODEL_EMB
import logging
import asyncio

logger = logging.getLogger(__name__)

system_prompt = {'role': 'system', 'content': 'pass'}

@ollama_errors_handler
async def send_message(history: list):    
    history = [system_prompt] + history
    
    try:
        resp = await client.chat(messages=history, model=LLM_MODEL)
        
        print(resp.message)
        return resp.message.content
    
    except Exception as e:
        print(e)

@ollama_errors_handler
async def embed_txt(target: list[str]):
    tasks = [
        emb_client.embeddings(prompt=text, model=LLM_MODEL_EMB)
        for text in target
    ]

    resp = await asyncio.gather(*tasks)

    vectors = [res.embedding for res in resp]
    print(vectors[0][:10])

    return vectors

@ollama_errors_handler
async def query_embed(query: str):
    logger.info('Начинаю векторизацию запроса...')
    
    resp = await emb_client.embeddings(prompt=query, model='nomic-embed-text')
    logger.info('Векторизация прошла успешно!')
    
    return resp.embedding