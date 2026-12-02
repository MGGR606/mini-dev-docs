import psycopg
import os
from src.modules.exceptions import database_error_handler
import logging
import json

DATABASE_URL = os.environ.get('DATABASE_URL')
logger = logging.getLogger(__name__)

class DBConnection:
    def __init__(self):
        self.conn = None

    async def __aenter__(self):
        try:
            self.conn = await psycopg.AsyncConnection.connect(DATABASE_URL)
            return self.conn
        except psycopg.OperationalError as e:
            raise ConnectionError("База данных PostgreSQL недоступна. Проверьте подключение") from e

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            if exc_type is None:
                await self.conn.commit()
            else:
                await self.conn.rollback()
            await self.conn.close()

@database_error_handler        
async def add_docs(file_path: str, chunks: str, embed: list):
    async with DBConnection() as conn:
            async with conn.cursor() as cur:
                logger.info('🔄 Подготавливаю данные для БД...')
                
                data_to_insert = [
                        (chunks.page_content, str(file_path), embed, json.dumps(chunks.metadata))
                        for chunks, embed in zip(chunks, embed)
                ]
                
                logger.info('ℹ️ Успешно! Записываю данные в БД...')
                
                await cur.execute('DELETE FROM documents_chunks WHERE file_path = %s', (str(file_path),))
                await cur.executemany("""INSERT INTO documents_chunks (content, file_path, embedding, metadata) VALUES (%s, %s, %s, %s)""", data_to_insert)
                logger.info('ℹ️ Успешно записанно в БД!')