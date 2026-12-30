from src.modules.database import DBConnection
            
async def init_db():
    try:
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:
                await cur.execute("""CREATE TABLE IF NOT EXISTS chats (
                                     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                                     created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                                     last_activity_at TIMESTAMPTZ NOT NULL DEFAULT now()
                                 );""")
                
                await cur.execute("""CREATE TABLE IF NOT EXISTS messages (
                                     id BIGINT GENERATED ALWAYS AS IDENTITY,
                                     chat_id UUID NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
                                     sender TEXT NOT NULL CHECK (sender IN ('user', 'assistant')),
                                     content TEXT NOT NULL,
                                     created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                                 );
                                 """)

                await cur.execute("""CREATE TABLE IF NOT EXISTS documents_chunks (
                                  id SERIAL PRIMARY KEY,
                                  content TEXT,
                                  file_path TEXT,
                                  embedding VECTOR(768),
                                  metadata JSONB,
                                  fts_tokens tsvector GENERATED ALWAYS AS (to_tsvector('russian', content)) STORED)
                                  """)
                await cur.execute("CREATE INDEX IF NOT EXISTS idx_messages_chat_id_id_desc ON messages (chat_id, id DESC);")
                await cur.execute("CREATE INDEX on documents_chunks USING gin (fts_tokens)")
                await cur.execute("CREATE INDEX on documents_chunks USING hnsw (embedding vector_cosine_ops)")
                
    except Exception as e:
        raise