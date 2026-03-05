from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID, uuid4

class Website(BaseModel):
    id : UUID = Field(default_factory=uuid4)
    url : str
    alias : str
    ultimo_status : Optional[str] = None
    latencia : float = 0.0
    
    # def __init__(self, url: str, alias: str, ultimo_status=None, latencia=0):
    #     self.url = url
    #     self.alias = alias
    #     self.ultimo_status = ultimo_status
    #     self.latencia = latencia  
    
    def __str__(self):
        return f"[{self.ultimo_status}] {self.alias} ({self.url}) - {self.latencia} ms"
    
    # def a_diccionario(self):
    #     return {
    #         "url": self.url,
    #         "alias": self.alias,
    #         "ultimo_status": self.ultimo_status,
    #         "latencia": self.latencia
    #     }
    
class ContentCheckWebsite(Website):
    keyword: str
       
    # def __init__(self, url, alias, keyword:str, ultimo_status:str=None, latencia:int=0):
    #     super().__init__(url, alias,ultimo_status,latencia)
    #     self.keyword = keyword    
        
    def __str__(self):
        return super().__str__() + f"[Keyword: {self.keyword}]"
    
    # def a_diccionario(self):
    #     result = super().a_diccionario()
    #     result["keyword"] = self.keyword
    #     return result
    