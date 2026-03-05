from typing import List
import random
import json
from website import *
import requests
from concurrent.futures import ThreadPoolExecutor

class Monitor():
    def __init__(self, sitios:List[Website]=None):
        if sitios is None:
            self.sitios = []
        else:
            self.sitios = sitios
        
    def agregar_sitio(self, sitio:Website):
        if not isinstance(sitio, Website):
            raise TypeError(f"Se esperaba un objeto Website, se recibió: {type(sitio)}")
        
        self.sitios.append(sitio)
        
    def ejecutar_chequeo_simulado(self):
        for sitio in self.sitios:
            sitio.ultimo_status = random.choice([200 , 404, 500])
            sitio.latencia = random.randint(50, 1000)
        
    def _ejecutar_chequeo_sitio(self, sitio:Website):
        try:
            response = requests.get(sitio.url, timeout=5)
            sitio.ultimo_status = str(response.status_code)
            sitio.latencia = response.elapsed.total_seconds() * 1000
            
            if isinstance(sitio, ContentCheckWebsite):
                if sitio.keyword not in response.text:
                    sitio.ultimo_status = "Keyword Not Found"
        except requests.exceptions.RequestException:
            sitio.ultimo_status = "Error"
            sitio.latencia = 0 
            
    def ejecutar_chequeo_paralelo(self, max_workers: int = 5):
        with ThreadPoolExecutor(max_workers) as executor:
            executor.map(self._ejecutar_chequeo_sitio, self.sitios)
            
        
    def ejecutar_chequeo_real(self):
        for sitio in self.sitios:
            try: 
                response = requests.get(sitio.url,timeout=5)
                sitio.ultimo_status = str(response.status_code)
                sitio.latencia = response.elapsed.total_seconds() * 1000
                
                if isinstance(sitio,ContentCheckWebsite):
                    if sitio.keyword not in response.text:
                        sitio.ultimo_status = "Keyword Not Found"
                        
            except requests.exceptions.RequestException:
                sitio.ultimo_status = "Error"
                sitio.latencia = 0 
                
    def __str__(self):
        cadena ="Sitios en monitoreo \n"
        
        for sitio in self.sitios:
            cadena += sitio.__str__() + "\n"
        
        return cadena
    
    def guardar_reporte(self,archivo: str):
        #diccionarios=[]
        #for sitio in self.sitios:
        #    diccionarios.append(sitio.a_diccionario())
            
        diccionarios = [s.a_diccionario() for s in self.sitios]
        with open(archivo, 'w', encoding='utf-8') as archivo:
            json.dump(diccionarios, archivo)
            
    def cargar_desde_archivo(self, archivo:str):
        
        with open(archivo, 'r', encoding='utf-8') as archivo_json:
            lista_de_diccionarios = json.load(archivo_json)
        
        self.sitios=[]
        
        for dic in lista_de_diccionarios:
            if 'keyword' in dic:
                self.sitios.append(ContentCheckWebsite(
                    dic["url"], 
                    dic["alias"], 
                    dic["keyword"], 
                    dic.get("ultimo_status"), 
                    dic.get("latencia", 0)
                    ))
            else:
                self.sitios.append(Website(
                    dic["url"], 
                    dic["alias"], 
                    dic.get("ultimo_status"), 
                    dic.get("latencia", 0)
                    )) 