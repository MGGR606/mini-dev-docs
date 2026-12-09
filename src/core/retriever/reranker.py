from FlagEmbedding import FlagReranker
import logging

logger = logging.getLogger(__name__)

class Reranker:
    def __init__(self):
        logger.info('Запускаю модель...')
        
        self.model = FlagReranker('BAAI/bge-reranker-v2-m3', use_fp16=True, device='cuda')
        
        logger.info('✅ Модель успешно запущена!')
    
    def rank(self, query: str, docs: list):
        final = []
        logger.info('Готовлю файлы для загрузки в модель...')
        for item in docs:
            res = [query, f"Имя файла: {item['file_name']}, заголовок: {item['header']}, содержимое: {item['content']}"]
            final.append(res)
            
        logger.info('Успешно! Делаю запрос к модели...')
        
        scores = self.model.compute_score(final, normalize=True, max_length=1024)
        logger.info('✅ Успешно! Модель выдала score')
        
        return [docs, f'Score для каждого документа: {scores}']
    
    def close(self):
        del self.model
        logger.info('Видеопамять успешно освобожденна!')