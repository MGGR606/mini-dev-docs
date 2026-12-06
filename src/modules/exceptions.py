from ollama import ResponseError
import logging
from functools import wraps
import psycopg

def database_error_handler(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        try:
            return await func(*args, **kwargs)
        
        except AttributeError as e:
            logger.error(f'❌ Ошибка структуры данных:  {e}', stacklevel=2)
            return False
        
        except TypeError as e:
            logger.error(f'❌ Ошибка серилизации:  {e}', stacklevel=2)
            return False
            
        except psycopg.errors.UndefinedTable as e:
            logger.critical(f"❌ [{func.__name__}] Критическая ошибка! Таблица не найдена! {e}", stacklevel=2)
            return False
            
        except psycopg.errors.UniqueViolation as e:
            logger.warning(f"❌ [{func.__name__}] Попытка дублирования уникального ключа: {e}", stacklevel=2)
            return False
            
        except psycopg.OperationalError as e:
            logger.error(f"❌ [{func.__name__}] База данных временно недоступна: {e}", stacklevel=2)
            return False
        
        except psycopg.errors.CannotCoerce:
            logger.debug("Ошибка. Скорее всего Ollama вернула False")
            return False

        except Exception as e:
            logger.warning(f"❌ [{func.__name__}] Непредвиденная ошибка: {e}")
            return False
            
    return wrapper

def ollama_errors_handler(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        try:
            return await func(*args, **kwargs)
        
        except ResponseError as e:
            error_msg = e.error.lower()

            if e.status_code == 404 or 'not found' in error_msg:
                logger.error(f'❌ [{func.__name__}] Данная модель не найдена', stacklevel=2)
                return False
            elif e.status_code == 400 or 'invalid' in error_msg:
                logger.error(f'❌ [{func.__name__}] Ошибка валидации входящих параметров запроса', stacklevel=2)
                return False
            elif e.status_code == 412 or 'newer version' in error_msg:
                logger.error(f'❌ [{func.__name__}] Невыполнение предварительных условий версии сервера', stacklevel=2)
                return False
            else:
                logger.error(f'❌ [{func.__name__}] Ошибка Ollama ({e.status_code}): {e.error}', stacklevel=2)
                return False

        except Exception as e:
            err_str = str(e).lower()

            if 'failed to connect' in err_str or 'accessible' in err_str:
                logger.error(f'❌ [{func.__name__}] Не удалось подключиться к Ollama. Проверьте подключение', stacklevel=2)
                return False
            elif 'context deadline exceeded' in err_str:
                logger.error(f'❌ [{func.__name__}] Сетевой таймаут. Сервер не ответил вовремя', stacklevel=2)
                return False
            elif 'address already in use' in err_str or 'eaddrinuse' in err_str:
                logger.error(f'❌ [{func.__name__}] Порт Ollama уже используется другим процессом. Освободите его или смените порт через OLLAMA_HOST', stacklevel=2)
                return False
            
            logger.error(f'❌  [{func.__name__}] Внутренняя ошибка при работе с Ollama: {e}', stacklevel=2)
            return False
        
    return wrapper