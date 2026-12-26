from src.modules.database import DBConnection
from src.modules.exceptions import database_error_handler
from uuid import UUID
import logging

logger = logging.getLogger(__name__)

@database_error_handler
async def search_chat(chat_id: UUID | None):
    try:
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:  
                if chat_id is None:
                    logger.info('[SEARCH_CHAT] ID не передали создаю новый..')
                    await cur.execute('INSERT INTO chats DEFAULT VALUES RETURNING id;')
                    row = await cur.fetchone()
                    return row[0], 1
                
                logger.info('[SEARCH_CHAT] ID не пустой проверю есть ли чат')
                await cur.execute('SELECT * FROM chats WHERE id = %s', (chat_id,))
                res = await cur.fetchone()
                
                if res is None:
                    logger.warning(f'[SEARCH_CHAT] Чат {chat_id} не найден!')
                    return None, None
                
                logger.info(f'[SEARCH_CHAT] Чат есть {res[0]}')
                return res[0], 0
        
    except Exception as e:
        logger.error(f'[SEARCH_CHAT] Произошла ошибка! {e}')
        return None
    
@database_error_handler
async def add_new_chat_message(chat_id: UUID | None, messages: list):
    try:
        insert = [(chat_id, msg['role'], msg['content']) for msg in messages]
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:
                await cur.executemany("""INSERT INTO messages (chat_id, sender, content)
                                               VALUES (%s, %s, %s)""", insert)
                logger.info('[ADD_NEW_CHAT_MESSAGE] Успешно записанно в БД')
            
    except Exception as e:
        logger.error(f'[ADD_NEW_CHAT_MESSAGE] Не удалось записать в БД. Ошибка: {e}')
        return f'Ошибка  {e}'
    
@database_error_handler
async def add_new_message(chat_id: UUID | None, messages: list):
    try:
        new_messages = messages[-2:]
        insert = [(chat_id, msg['role'], msg['content']) for msg in new_messages]
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:
                await cur.executemany("""INSERT INTO messages (chat_id, sender, content)
                                               VALUES (%s, %s, %s)""", insert)
                logger.info('[ADD_NEW_MESSAGE] Успешно записанно в БД')
                
    except Exception as e:
        logger.error(f'Не удалось записать в БД. Ошибка: {e}')
        return f'Ошибка  {e}'
    
@database_error_handler
async def read_chat_content(chat_id: UUID):
    try:
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:
                await cur.execute("""SELECT sender, content
                                  FROM messages
                                  WHERE chat_id = %s
                                  """, (chat_id,))
                return await cur.fetchall()
            
    except Exception as e:
        return f'Ошибка {e}'
    
@database_error_handler
async def del_chat(chat_id: UUID):
    try:
        async with DBConnection() as conn:
            await conn.set_autocommit(True)
            async with conn.cursor() as cur:
                await cur.execute('DELETE FROM chats WHERE id = %s RETURNING id', (chat_id,))
                res = await cur.fetchone()
                if res:
                    logger.info('[DELETE_CHAT] Чат успешно удален!')
                    return 'Чат удален'
                logger.info('[DELETE_CHAT] Чат не удален, или не найден')
                return '[DELETE_CHAT] Чат не удален, или не найден'
            
    except Exception as e:
        logger.error(e)
        return None