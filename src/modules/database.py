import os
import psycopg
import logging

logger = logging.getLogger(__name__)
DATABASE_URL = os.environ.get('DATABASE_URL')

class DBConnection:
    def __init__(self):
        self.conn = None

    async def __aenter__(self):
        try:
            self.conn = await psycopg.AsyncConnection.connect(DATABASE_URL)
            return self.conn
        except psycopg.OperationalError as e:
            logger.critical('База данных PostgreSQL недоступна. Проверьте подключение')

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            if self.conn:
                if exc_type is None:
                    await self.conn.commit()
                else:
                    logger.error(f'Ошибка: {exc_val}', exc_info=(exc_type, exc_val, exc_tb))
                    await self.conn.rollback()
                await self.conn.close()
        except Exception as e:
            logger.error(f'Ошибка при запуске БД: {exc_val}', exc_info=(exc_type, exc_val, exc_tb))
            raise