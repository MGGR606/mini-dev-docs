from src.modules.exceptions import database_error_handler
from src.modules.database import DBConnection
from src.core.schema import query_search
import logging

logger = logging.getLogger(__name__)

@database_error_handler        
async def keyword_search(search: query_search):
    async with DBConnection() as conn:
            async with conn.cursor() as cur:
                logger.info('Начинаю поиск по словам...')
                await cur.execute("""
                            SELECT id, content, file_path, metadata
                            FROM documents_chunks
                            WHERE fts_tokens @@ websearch_to_tsquery('russian', %s)
                            ORDER BY ts_rank_cd(fts_tokens, websearch_to_tsquery('russian', %s)) DESC
                            LIMIT %s
                            """, (search.query, search.query, search.limit))
                answer = await cur.fetchall()
                
                result = []
                
                for item in answer:
                    res = {
                        'id': item[0],
                        'file_name': item[2],
                        'content': item[1],
                        'header': item[3]['header']
                    }
                    result.append(res)
                    
                if len(result) == 0:
                    logger.info('Поиск не удался. Документов по запросу не найдено')
                    return 'Ничего не найдено'
                    
                logger.info(f'Успешно! {result}')
                
                return result
                
@database_error_handler
async def vector_search(search: query_search):
    async with DBConnection() as conn:
        async with conn.cursor() as cur:
            logger.info('Начинаю поиск по векторам...')
            
            await cur.execute("""
                              SELECT id, content, file_path, metadata
                              FROM documents_chunks
                              ORDER BY embedding <=> %s::vector
                              LIMIT %s
                              """, (search.query, search.limit))
            
            answer = await cur.fetchall()
            
            result = []
            
            for item in answer:
                res = {
                    'id': item[0],
                    'file_name': item[2],
                    'content': item[1],
                    'header': item[3]['header']
                    
                }
                result.append(res)
            
            if len(result) == 0:
                logger.info('Поиск не удался. Документов по запросу не найдено')
                return 'Ничего не найдено'
                
            logger.info(f'Успешно! {result}')
            
            return result