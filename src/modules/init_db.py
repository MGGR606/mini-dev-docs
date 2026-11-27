import psycopg
import os
from fastapi import HTTPException

DATABASE_URL = os.environ.get('DATABASE_URL')

class DBConnection:
    def __init__(self):
        self.conn = None

    async def __aenter__(self):
        try:
            self.conn = await psycopg.AsyncConnection.connect(DATABASE_URL)
            return self.conn
        except psycopg.OperationalError as e:
            raise HTTPException(status_code=503, detail="База данных PostgreSQL недоступна. Проверьте подключение.")

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            if exc_type is None:
                await self.conn.commit()
            else:
                await self.conn.rollback()
            await self.conn.close()
            
async def init_db():
    async with DBConnection() as conn:
        await conn.set_autocommit(True)
        async with conn.cursor() as cur:
            await cur.execute("""CREATE TABLE IF NOT EXISTS users (
                              id SERIAL PRIMARY KEY)""")
            await cur.execute("""CREATE TABLE IF NOT EXISTS messages (
                              id SERIAL PRIMARY KEY,
                              chat_id INT NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
                              sender VARCHAR(20) NOT NULL CHECK (sender IN ('user', 'assistant', 'system')),
                              content TEXT NOT NULL)""")
            await cur.execute("""CREATE TABLE IF NOT EXISTS documents_chunks (
                              id SERIAL PRIMARY KEY,
                              content TEXT,
                              file_path TEXT,
                              embedding VECTOR(768),
                              metadata JSONB
                              )""")