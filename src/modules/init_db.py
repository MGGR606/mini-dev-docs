from src.modules.database import DBConnection
            
async def init_db():
    try:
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
                                  metadata JSONB,
                                  fts_tokens tsvector GENERATED ALWAYS AS (to_tsvector('russian', content)) STORED)
                                  """)

                await cur.execute("""CREATE INDEX on documents_chunks USING gin (fts_tokens)""")
                await cur.execute("""CREATE INDEX on documents_chunks USING hnsw (embedding vector_cosine_ops)""")
    except Exception as e:
        raise