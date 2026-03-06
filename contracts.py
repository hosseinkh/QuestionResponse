from pydantic import BaseModel

class DocumentText(BaseModel):
    text: str
    file_name:str