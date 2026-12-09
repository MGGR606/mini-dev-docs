import os
import psycopg
import logging
from psycopg_pool import AsyncConnectionPool

logger = logging.getLogger(__name__)
DATABASE_URL = os.environ.get('DATABASE_URL')
MIN_CONNECTIONS = int(os.environ.get('MIN_CONNECTIONS', 1))
MAX_CONNECTIONS = int(os.environ.get('MAX_CONNECTIONS', 10))

pool = AsyncConnectionPool(conninfo=DATABASE_URL, min_size=MIN_CONNECTIONS, max_size=MAX_CONNECTIONS, open=False)

class DBConnection:
    async def __aenter__(self):
        try:
            if pool.closed:
                await pool.open()
            self.conn_ctx = pool.connection()
            self.conn = await self.conn_ctx.__aenter__()
            return self.conn
        except psycopg.OperationalError as e:
            logger.critical('База данных PostgreSQL недоступна. Проверьте подключение')

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.conn.__aexit__(exc_type, exc_val, exc_tb)