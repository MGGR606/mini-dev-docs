from src.modules.ollama_config import emb_client #потом добавить обычного клиента
from src.modules.exceptions import ollama_errors_handler
#from src.modules.ollama_config import LLM_MODEL
from src.modules.ollama_config import LLM_MODEL_EMB
import logging
import asyncio

logger = logging.getLogger(__name__)

#system_prompt = {'role': 'system', 'content': 'pass'}
#
#@ollama_errors_handler
#async def send_message(history: list):    
#    history = [system_prompt] + history
#    
#    try:
#        resp = await client.chat(messages=history, model=LLM_MODEL)
#        
#        print(resp.message)
#        return resp.message.content
#    
#    except Exception as e:
#        print(e)
#ТРЕБУЕТ ДОРАБОТКИ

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
    logger.info('[EMBEDDING_QUERY] Начинаю векторизацию запроса...')
    
    resp = await emb_client.embeddings(prompt=query, model='nomic-embed-text')
    logger.info('[EMBEDDING_QUERY] Векторизация прошла успешно!')
    
    return resp.embedding