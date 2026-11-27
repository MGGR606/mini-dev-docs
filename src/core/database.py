import psycopg
import os
from fastapi import HTTPException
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
            
async def add_docs(file_path: str, chunks: str, embed: list):
    async with DBConnection() as conn:
            async with conn.cursor() as cur:
                logger.info('Подготавливаю данные для БД...')
                
                try:
                    data_to_insert = [
                        (chunks.page_content, str(file_path), embed, json.dumps(chunks.metadata))
                        for chunks, embed in zip(chunks, embed)
                    ]
                except AttributeError as e:
                    logger.error(f'Ошибка структуры данных:  {e}')
                    raise
                except TypeError as e:
                    logger.error(f'Ошибка серилизации:  {e}')
                    raise
                except Exception as e:
                    logger.critical(f'Критическая ошибка при работе с данными:  {e}')
                    raise
                
                logger.info('Успешно! Записываю данные в БД...')
                
                try:
                    await cur.execute('DELETE FROM documents_chunks WHERE file_path = %s', (str(file_path),))
                    await cur.executemany("""INSERT INTO documents_chunks (content, file_path, embedding, metadata) VALUES (%s, %s, %s, %s)""", data_to_insert)
                    logger.info('Успешно записанно в БД!')
                except psycopg.errors.UndefinedTable:
                    logger.error('Таблица не найдена или не создана!')
                    raise HTTPException(status_code=500, detail='Таблица не найдена или не создана')
                except Exception as e:
                    logger.critical(f'Критическая ошибка при работе с БД:  {e}')
                    raise 