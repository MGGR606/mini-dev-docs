from ollama import AsyncClient
import os
import ollama
from fastapi import HTTPException
import asyncio

LLM_MODEL = os.environ.get('LLM_MODEL', 'qwen2.5:coder')
OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://localhost:11434')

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
        
async def embed_txt(target: list[str]):
    client = AsyncClient(host=OLLAMA_URL)
    
    try:
        tasks = [
            client.embeddings(prompt=text,model='nomic-embed-text')
            for text in target
        ]
        
        resp = await asyncio.gather(*tasks)
        
        vectors = [res.embedding for res in resp]
        print(vectors[0][:10])
        
        return vectors
    except ollama.ResponseError as e:
        error_msg = e.error.lower()

        if e.status_code == 404 or 'not found' in error_msg:
            raise ValueError('Модель не найдена.') from e
        elif e.status_code == 400 or 'invalid' in error_msg:
            raise ValueError('Ошибка валидации входящих параметров запроса.') from e
        elif e.status_code == 412 or 'newer version' in error_msg:
            raise RuntimeError('Невыполнение предварительных условий версии сервера.') from e
        else:
            raise RuntimeError(f'Ошибка Ollama ({e.status_code}): {e.error}') from e

    except Exception as e:
        err_str = str(e).lower()

        if 'failed to connect' in err_str or 'accessible' in err_str:
            raise ConnectionError('Не удалось подключиться к Ollama. Проверьте подключение.') from e
        elif 'context deadline exceeded' in err_str:
            raise TimeoutError('Сетевой таймаут. Сервер не ответил вовремя.') from e
        elif 'address already in use' in err_str or 'eaddrinuse' in err_str:
            raise RuntimeError('Порт Ollama уже используется другим процессом. Освободите его или смените порт через OLLAMA_HOST.') from e

        raise RuntimeError(f'Внутренняя ошибка при работе с Ollama: {e}') from e