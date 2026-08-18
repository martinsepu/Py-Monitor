from typing import List
import random
import json
from website import *
import requests
from concurrent.futures import ThreadPoolExecutor
import logging

class Monitor():
    def __init__(self, sitios:List[Website]=None):
        if sitios is None:
            self.sitios = []
        else:
            self.sitios = sitios
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(filename='logs.log', encoding='utf-8', level=logging.INFO)
        
    def agregar_sitio(self, sitio:Website):
        if not isinstance(sitio, Website):
            raise TypeError(f"Se esperaba un objeto Website, se recibió: {type(sitio)}")
        self.sitios.append(sitio)
        
    def ejecutar_chequeo_simulado(self):
        self.logger.info("Ejecutando chequeo simulado de sitios web.")
        for sitio in self.sitios:
            sitio.ultimo_status = random.choice([200 , 404, 500])
            sitio.latencia = random.randint(50, 1000)
        self.logger.info("Chequeo simulado completado.")
        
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
        self.guardar_reporte("reporte.json")
            
        
    def ejecutar_chequeo_real(self):
        for sitio in self.sitios:
            try: 
                response = requests.get(sitio.url,timeout=5)
                sitio.ultimo_status = str(response.status_code)
                sitio.latencia = response.elapsed.total_seconds() * 1000
                
                if isinstance(sitio,ContentCheckWebsite):
                    if sitio.keyword not in response.text:
                        sitio.ultimo_status = "Keyword Not Found"
                        self.logger.warning(f"Keyword '{sitio.keyword}' not found in {sitio.url}")
                        
            except requests.exceptions.RequestException:
                sitio.ultimo_status = "Error"
                sitio.latencia = 0 
                self.logger.error("Error de red")
                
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
            
    def cargar_desde_archivo(self, archivo: str):
        with open(archivo, 'r', encoding='utf-8') as archivo_json:
            lista_de_diccionarios = json.load(archivo_json)
        
        self.sitios.clear()
        
        for dic in lista_de_diccionarios:
            if 'keyword' in dic:
                self.sitios.append(ContentCheckWebsite(**dic))
            else:
                self.sitios.append(Website(**dic))
    
    def generar_reporte_sitios(self):
        """devolver un reporte rápido (diccionario) con:
        total_sitios: cantidad total.
        sitios_online: cantidad con status 200.
        sitios_offline: cantidad con status "Error" o != 200.
        latencia_promedio: el promedio de latencia de solo los sitios que están online."""

        online = [sitio for sitio in self.sitios if str(sitio.ultimo_status) == "200"]
        offline = [sitio for sitio in self.sitios if str(sitio.ultimo_status) != "200"]
        latencias = [sitio.latencia for sitio in online]

        return {
            "total_sitios": len(self.sitios),
            "sitios_online": len(online),
            "sitios_offline": len(offline),
            "latencia_promedio": sum(latencias) / len(latencias) if latencias else 0
        }