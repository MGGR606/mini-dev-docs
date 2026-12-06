from dotenv import load_dotenv

load_dotenv()

from src.core.schema import message_send, query_search
from fastapi import FastAPI
from src.modules.ollama import send_message
from contextlib import asynccontextmanager
from src.modules.init_db import init_db
from src.core.parsing_docs.retriever import keyword_search
from src.modules.ollama import query_embed
from src.core.parsing_docs.retriever import vector_search

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    
    yield
    
    pass
    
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
    txt = await query_embed(search.query)
    if txt is not False and txt is not None:
        search.query = txt
        resp = await vector_search(search)
        return resp
    return 'Ошибка!'