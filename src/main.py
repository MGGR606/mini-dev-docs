from dotenv import load_dotenv

load_dotenv()

import sys
import asyncio
from src.core.schema import message_send, query_search
from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.modules.init_db import init_db
from src.core.retriever.db_search import keyword_search
from src.core.retriever.ollama_client import embed_query
from src.core.retriever.db_search import vector_search
from src.core.retriever.db_search import keyword_search
from src.core.retriever.rrf import rrf
from src.core.retriever.db_search import hybrid_search
from src.core.retriever.reranker import Reranker
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ])

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

@asynccontextmanager
async def lifespan(app: FastAPI):
    global reranker
    reranker = Reranker()
    await init_db()
    
    yield
    
    reranker.close()
    
app = FastAPI(title='Mini Dev Docs', version='1.0.0', lifespan=lifespan)    

@app.get('/')
async def root():
    return {'status': 'ok'}

@app.post('/chat/{id}')
async def post_in_chat(id: int, message: message_send):
    return 'В разработке...'
@app.get('/chat/{id}')
async def get_chat(id: int):
    return 'В разработке...'

@app.delete('/chat/{id}')
async def delete_chat(id: int):
    return 'В разработке...'

@app.post('/hybrid_search')
async def hybrid_search(search: query_search):
    result_keyword = await keyword_search(search) #Полнотекстовый поиск
    search.query = await embed_query(search.query) #Векторизация запроса
    if search.query is not False and search.query is not None:
        result_vector = await vector_search(search) #Векторный поиск
        scores = rrf([result_keyword, result_vector]) #индекс 0 == id документа, а индекс 1 == score документа 
        res = await hybrid_search(scores) #Результат
        return res
    return 'Ошибка! Попробуйте позже'