from src.modules.exceptions import database_error_handler
from src.modules.database import DBConnection
from src.core.retriever.ollama_emb_client import embed_query
from src.core.retriever.rrf import rrf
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
async def hybrid_search(search: query_search):
    request = search.query
    
    if search.query == False and search.query == None:
        return 'Ошибка!'
    
    result_keyword = await keyword_search(search) #Полнотекстовый поиск
    search.query = await embed_query(search.query) #Векторизация запроса
    result_vector = await vector_search(search) #Векторный поиск
    scores = rrf([result_keyword, result_vector]) #индекс 0 == id документа, а индекс 1 == score документа 

    async with DBConnection() as conn:
        async with conn.cursor() as cur:
            ids = [item[0] for item in scores]
            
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
            return request, result