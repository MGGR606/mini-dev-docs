from src.modules.exceptions import database_error_handler
from src.modules.database import DBConnection
from src.core.schema import query_search
import logging

logger = logging.getLogger(__name__)

@database_error_handler        
async def keyword_search(search: query_search) -> list[int]:
    async with DBConnection() as conn:
            async with conn.cursor() as cur:
                logger.info('[KEYWORD_SEARCH] Начинаю поиск по словам...')
                
                await cur.execute("""
                            SELECT id
                            FROM documents_chunks
                            WHERE fts_tokens @@ websearch_to_tsquery('russian', %s)
                            ORDER BY ts_rank_cd(fts_tokens, websearch_to_tsquery('russian', %s)) DESC
                            LIMIT %s
                            """, (search.query, search.query, search.limit))
                rows = await cur.fetchall()
                
                result = [row[0] for row in rows]
                if not result:
                    logger.error('[KEYWORD_SEARCH] Не удалось получить данные')
                    return []
                
                logger.info(f'[KEYWORD_SEARCH] Успешно! {result}')
                
                return result
                
@database_error_handler
async def vector_search(search: query_search) -> list[int]:
    async with DBConnection() as conn:
        async with conn.cursor() as cur:
            logger.info('[VECTOR_SEARCH] Начинаю поиск по векторам...')
            
            await cur.execute("""
                              SELECT id
                              FROM documents_chunks
                              ORDER BY embedding <=> %s::vector
                              LIMIT %s
                              """, (search.query, search.limit))
            rows = await cur.fetchall()
            
            result = [row[0] for row in rows]
            if not result:
                logger.error('[VECTOR_SEARCH] Не удалось получить данные')
                return []
                
            logger.info(f'[VECTOR_SEARCH] Успешно! {result}')
            
            return result

@database_error_handler
async def hybrid_search(results: list):
    async with DBConnection() as conn:
        async with conn.cursor() as cur:
            ids = [item[0] for item in results]
            
            if not ids:
                logger.error('[HYBRID_SEACRH] Не найдено ни одного ID в результатах')
                return []
            
            logger.info('[HYBRID_SEACRH] Делаю запрос к БД...')
            
            await cur.execute("""SELECT id, content, file_path, metadata->>'header'
                              FROM documents_chunks
                              WHERE id = ANY(%s)
                              ORDER BY array_position(%s, id)""", (ids, ids))
            
            result = await cur.fetchall()
            if not result:
                logger.error('[HYBRID_SEACRH] Не удалось получить данные')
                return []
            
            logger.info('[HYBRID_SEACRH] Успешно! Гибридный поиск выполнен успешно!')
            return result