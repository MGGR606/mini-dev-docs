from dotenv import load_dotenv

load_dotenv()

#INIT
import sys
import asyncio
import logging
from uuid import UUID
from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.modules.init_db import init_db

#CHAT SYSTEM AND LLM
from src.core.llm.chat_service import del_chat
from src.core.llm.chat_service import search_chat
from src.core.llm.chat_service import add_new_chat_message
from src.core.llm.chat_service import add_new_message
from src.core.llm.chat_service import read_chat_content
from src.core.llm.ollama_client import send_message
from src.core.llm.ollama_client import new_chat_send_message

#SCHEMA
from src.core.schema import message_send, query_search

#RAG
from src.core.retriever.db_search import hybrid_search
from src.core.retriever.reranker import Reranker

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

@app.post('/chat')
async def post_in_chat(search: query_search, id: UUID | None = None):
    id_chat, new_chat = await search_chat(chat_id=id)
    if id_chat is None:
        return 'Произошла ошибка при поиске чата'
    req, res = await hybrid_search(search=search)
    request = f'Входные данные: {res}, Запрос пользователя: {req}'
    
    if new_chat == 1:
        result, mess = await new_chat_send_message(request=request, query=req)
        res = await add_new_chat_message(chat_id=id_chat, messages=mess)
        return result, f'ID вашего чата: {id_chat}. Запомните его или запишите куда то'
    
    messages = await read_chat_content(chat_id=id_chat)
    result, mess = await send_message(request=request, query=req, mess=messages)
    res = await add_new_message(chat_id=id_chat, messages=mess)
    return result

@app.delete('/chat/{id}')
async def delete_chat(id: UUID):
    id_chat, nw_chat = await search_chat(chat_id=id)
    if id_chat is None:
        return 'Чат не найден!'
    res = await del_chat(id_chat)
    return res