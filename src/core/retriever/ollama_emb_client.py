from src.modules.ollama_config import emb_client
from src.modules.exceptions import ollama_errors_handler
from src.modules.ollama_config import LLM_MODEL_EMB
import logging
import asyncio

logger = logging.getLogger(__name__)

@ollama_errors_handler
async def embed_docs(target: list[str]):
    tasks = [
        emb_client.embeddings(prompt=text, model=LLM_MODEL_EMB)
        for text in target
    ]
    
    logger.info('[EMBEDDING_DOCS] Начинаю векторизацию документов...')
    resp = await asyncio.gather(*tasks)

    vectors = [res.embedding for res in resp]
    logger.info(f'[EMBEDDING_DOCS] Успешно! {vectors[0][:10]}')

    return vectors

@ollama_errors_handler
async def embed_query(query: str):
    try:
        logger.info('[EMBEDDING_QUERY] Начинаю векторизацию запроса...')
        
        resp = await emb_client.embeddings(prompt=query, model='nomic-embed-text')
        logger.info('[EMBEDDING_QUERY] Векторизация прошла успешно!')
        
        return resp.embedding
    
    except Exception as e:
        print(e)
        return None