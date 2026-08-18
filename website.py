from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID, uuid4

class Website(BaseModel):
    id : UUID = Field(default_factory=uuid4)
    url : str
    alias : str
    ultimo_status : Optional[str] = None
    latencia : float = 0.0
    
    def __str__(self):
        return f"[{self.ultimo_status}] {self.alias} ({self.url}) - {self.latencia} ms"
    
class ContentCheckWebsite(Website):
    keyword: str
        
    def __str__(self):
        return super().__str__() + f"[Keyword: {self.keyword}]"

class Transceptor(BaseModel):
    nombre : str
    inversion : bool
    
    def corregir_data(self, raw_payload: str,good_chunk:int = 4, full_chunk: int = 6) -> str:
        cadena_corregida=""
        for bit in range(0, len(raw_payload), full_chunk):
            good_data = raw_payload[bit:bit+good_chunk]
            cadena_corregida+=good_data
        return cadena_corregida
    
    def data_inversion(self, payload: str) -> str:
        inverse_payload = "".join("1" if bit == "0" else "0" for bit in payload)
        
        return inverse_payload
    
    def desempaquetar(self, payload: str, header_lengh: int) -> str:
        message = payload[header_lengh : -header_lengh]
        
        return message
    
    def decode(self, message: str) -> str:
        decode_message= "".join(chr(int(message[i : i+8], 2)) for i in range(0, len(message), 8))
        
        return decode_message
    
    def decodificar_mensaje(self, raw_payload: str) -> str:
        payload = self.corregir_data(raw_payload, good_chunk=4, full_chunk=6)
       
        if self.inversion: 
            payload = self.data_inversion( payload)
        
        message = self.desempaquetar(payload, 8)
        
        final_message= self.decode( message)
        
        return final_message
    
    def __str__(self):
        return f"{self.nombre} - {self.inversion}"

if __name__ == "__main__":
    t1 = Transceptor(nombre="Sensor-Norte", inversion=False)
    payload_1 = "111100000011010001111110010000101111000010111101"
    print(f"Resultado 1: {t1.decodificar_mensaje(payload_1)}") # DEBE IMPRIMIR: OK

    t2 = Transceptor(nombre="Sensor-Sur", inversion=True)
    payload_2 = "010111010111101111100111101111111011101111011011101111001111010111010111"
    print(f"Resultado 2: {t2.decodificar_mensaje(payload_2)}") # DEBE IMPRIMIR: FAIL