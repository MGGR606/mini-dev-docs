import logging

logger = logging.getLogger(__name__)

def rrf(search_result: list, k=60):
    logger.info('Сверяю лучшие ответы...')
    scores={}
    for result in search_result:
        for rank, doc_id in enumerate(result, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1 / (k + rank)
    logger.info('Готово! Ранжирование RRF успешно выполнено. Сформированы оценки ответов')
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)