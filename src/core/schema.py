from pydantic import BaseModel, Field

class Message_send(BaseModel):
    message: str = Field(..., min_length=1, description='Сообщение не может быть пустым!')