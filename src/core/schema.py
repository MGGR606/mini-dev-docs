from pydantic import BaseModel, Field

class message_send(BaseModel):
    message: str = Field(..., min_length=1, description='Сообщение не может быть пустым!')

class query_search(BaseModel):
    query: str = Field(..., min_length=1, description='Запрос не может быть пустым!')
    limit: int = Field(..., ge=1, le=7, description='Лимит на получение результатов.')