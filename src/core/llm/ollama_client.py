from src.modules.ollama_config import client
from src.modules.ollama_config import LLM_MODEL
from src.modules.exceptions import ollama_errors_handler
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

prompt_file = Path('src/core/llm/prompt.md')

@ollama_errors_handler
async def send_message(query: str):
    SYSTEM_PROMPT = prompt_file.read_text(encoding='utf-8')
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT},
                 {'role': 'user', 'content': query}]
    
    resp = await client.chat(model=LLM_MODEL, messages=messages)
    
    print(resp.message.content)
    return resp.message.content