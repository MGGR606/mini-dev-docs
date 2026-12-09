from dotenv import load_dotenv

load_dotenv()

import sys
import asyncio
from src.core.schema import message_send, query_search
from fastapi import FastAPI
from src.core.retriever.ollama_client import send_message
from contextlib import asynccontextmanager
from src.modules.init_db import init_db
from src.core.retriever.db_search import keyword_search
from src.core.retriever.ollama_client import query_embed
from src.core.retriever.db_search import vector_search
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
    resp = await send_message([{'role': 'user', 'content': message.message}])
    return resp

@app.get('/chat/{id}')
async def get_chat(id: int):
    return 'В разработке...'

@app.delete('/chat/{id}')
async def delete_chat(id: int):
    return 'В разработке...'

@app.post('/keyword/')
async def search_word(search: query_search):
    resp = await keyword_search(search)
    return resp

@app.post('/embed/')
async def search_embed(search: query_search):
    txt = search.query
    search.query = await query_embed(search.query)
    if search.query is not False and search.query is not None:
        resp = await vector_search(search)
        res = reranker.rank(txt, resp)
        return res
    return 'Ошибка!'