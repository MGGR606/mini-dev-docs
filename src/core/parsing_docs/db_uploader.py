from src.modules.exceptions import database_error_handler
from src.modules.database import DBConnection
import logging
import json

logger = logging.getLogger(__name__)

@database_error_handler        
async def add_docs(file_path: str, chunks: str, embed: list):
    async with DBConnection() as conn:
            async with conn.cursor() as cur:
                logger.info('Подготавливаю данные для БД...')
                
                data_to_insert = [
                        (chunks.page_content, str(file_path), embed, json.dumps(chunks.metadata))
                        for chunks, embed in zip(chunks, embed)
                ]
                
                logger.info('Успешно! Записываю данные в БД...')
                
                await cur.execute('DELETE FROM documents_chunks WHERE file_path = %s', (str(file_path),))
                await cur.executemany("""INSERT INTO documents_chunks (content, file_path, embedding, metadata) VALUES (%s, %s, %s, %s)""", data_to_insert)
                logger.info('Успешно записанно в БД!')