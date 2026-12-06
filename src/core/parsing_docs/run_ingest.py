from dotenv import load_dotenv

load_dotenv()

import asyncio
import selectors
from src.core.parsing_docs.ingest import ingest_files
import logging
from src.core.parsing_docs.retriever import vector_search

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ])

async def main(user_input: str):
    res = await vector_search(query='распаковка тела запроса сжатие пользовательский класс функция маршрутизатор спецификация метаданные', limit=3)
    #res = await ingest_files(user_input)
    
if __name__ == '__main__':
    user_input = input('Вставьте или введите путь к папке с файлами:  ')
    asyncio.run(main(user_input), loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()),)