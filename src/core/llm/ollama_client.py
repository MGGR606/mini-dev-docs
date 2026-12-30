from src.modules.ollama_config import client
from src.modules.ollama_config import LLM_MODEL
from src.modules.exceptions import ollama_errors_handler
from src.core.llm.load_prompt import SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)

@ollama_errors_handler
async def new_chat_send_message(request: str, query: str):
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': request}]
    msg_in_db = [{'role': 'user', 'content': query}]
    logger.info(f'Делаю запрос модели: {LLM_MODEL}...')
    
    resp = await client.chat(model=LLM_MODEL, messages=messages, think=True)
    result = resp.message.content
    
    if result:
        logger.info('Модель успешно выдала ответ')
        msg_in_db.append({'role': 'assistant', 'content': result})
        return result, msg_in_db
    
    logger.warning('Модель отдала пустой текст')
    return None, []
    
@ollama_errors_handler
async def send_message(request: str, query: str, mess: list):
    messages = [{'role': sender, 'content': content}
                for sender, content in mess]
    msg_in_db = messages.copy()

    messages.insert(0, {'role': 'system', 'content': SYSTEM_PROMPT})
    messages.append({'role': 'user', 'content': request})
    msg_in_db.append({'role': 'user', 'content': query})

    logger.info(f'Делаю запрос модели: {LLM_MODEL}...')
    resp = await client.chat(model=LLM_MODEL, messages=messages, think=True)
    result = resp.message.content

    if result:
        logger.info('Модель успешно выдала ответ')
        msg_in_db.append({'role': 'assistant', 'content': result})
        return result, msg_in_db

    logger.warning('Модель отдала пустой текст')
    return None, []