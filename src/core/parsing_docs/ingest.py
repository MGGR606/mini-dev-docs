from pathlib import Path
import logging
import asyncio
from src.core.parsing_docs.text_spliter import split_text
from src.core.parsing_docs.clean_docs import clean_fastapi_docs
from src.core.retriever.ollama_emb_client import embed_docs
from src.core.parsing_docs.db_uploader import add_docs

logger = logging.getLogger(__name__)

async def ingest_files(file_path: Path) -> dict:
    
    file_path = Path(file_path)
    
    if not file_path.exists():
        logger.error(f'❌ Данный путь не найден:  {file_path}')
        raise FileNotFoundError(f'❌ Данный путь не найден:  {file_path}')
    
    files = await asyncio.to_thread(file_path.rglob, '*.md')
    files = list(files)
    
    if not files:
        logger.error(f'❌ В данном пути нет файлов!')
        raise FileNotFoundError('❌ В данном пути нет файлов!')
    
    ready_files = []
    failed_files = []
    
    logger.info(f'Обрабатываю {len(files)} файлов')
    
    file_index = 0
    
    for file in files:
        file_index += 1
        
        try:
            logger.info(f'[{file_index}/{len(files)}] Работаю с файлом:  {file.name}')
            filepath = file.relative_to(file_path)
            
            txt = await asyncio.to_thread(file.read_text, encoding='utf-8')
            
            logger.info('Очищаю файл...')
            txt = clean_fastapi_docs(txt)
            logger.info('Текст успешно очищен от мусора')
            
            logger.info('Начинаю разбивать текст...')
            split_txt = split_text(txt, str(filepath))
            logger.info('Текст успешно разбит на части и заголовки')
            
            logger.info('Запуск векторизации...')
            txt_to_emb = [chunk.page_content for chunk in split_txt]
            emb = await embed_docs(txt_to_emb)
            
                
            await add_docs(file_path=filepath, chunks=split_txt, embed=emb)
            ready_files.append(file.name)
            logger.info(f'✅ Файл успешно обработан! {file.name}')
            
        except Exception as e:
            failed_files.append(file.name)
            continue
        
    if len(ready_files) == 0:
        pass
    else:
        logger.info(f'✅ Успешно! {len(ready_files)} успешно обработанно:   \n {ready_files}')
    if len(failed_files) > 0:
        logger.info(f'❌ Не удалось обработать файлы (всего {len(failed_files)}): \n {failed_files}')      
    
    return {'status': 'success', 'files': ready_files}