from dotenv import load_dotenv

load_dotenv()

from src.core.schema import Message_send
from fastapi import FastAPI
from src.modules.ollama import send_message
from contextlib import asynccontextmanager
from src.modules.init_db import init_db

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
async def post_in_chat(id: int, message: Message_send):
    resp = await send_message([{'role': 'user', 'content': message.message}])
    return resp

@app.get('/chat/{id}')
async def get_chat(id: int):
    pass

@app.delete('/chat/{id}')
async def delete_chat(id: int):
    pass