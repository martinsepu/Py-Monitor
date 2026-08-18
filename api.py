from fastapi import FastAPI, HTTPException, status, BackgroundTasks
from contextlib import asynccontextmanager
from typing import Optional, List
from monitor import Monitor
from website import *
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

@asynccontextmanager
async def lifespan(app: FastAPI):
    monitor = Monitor(sitios_db)
    try:
        monitor.cargar_desde_archivo("reporte.json")
    except FileNotFoundError:
        pass
    yield
    
app = FastAPI(title="PyQA Monitor API", lifespan=lifespan)

sitios_db = []

# class SitioBase (BaseModel):
#     id: UUID = Field(default_factory=uuid4)
#     url: str
#     alias: str
#     ultimo_status: Optional[str] = None
#     latencia: float = 0.0
    
class SitioUpdate(BaseModel):
    url: Optional[str] = None
    alias: Optional[str] = None
    ultimo_status: Optional[str] = None
    latencia: Optional[float] = None
    keyword: Optional[str] = None


@app.get("/sitios", response_model=List[ContentCheckWebsite | Website])
def obtener_sitios():
    return sitios_db

@app.get("/sitios/salud", response_model=dict)
def obtener_reporte_sitios():
    monitor = Monitor(sitios_db)
    return monitor.generar_reporte_sitios()

@app.get("/sitios/{id}", response_model=ContentCheckWebsite | Website)
def obtener_sitio_por_id(id:UUID):
    found_sitio = next((sitio for sitio in sitios_db if sitio.id == id), None)
    if found_sitio:
        return found_sitio
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=" Item not found"
            ) 
    
@app.post("/sitios", response_model=ContentCheckWebsite | Website, status_code=status.HTTP_201_CREATED)
def crear_sitio(sitio: ContentCheckWebsite | Website):
    sitios_db.append(sitio)
    return sitio

@app.delete("/sitios/{id}", response_model=ContentCheckWebsite | Website)
def eliminar_sitio(id:UUID):
    for index, sitio in enumerate(sitios_db):
        if sitio.id == id:
            return sitios_db.pop(index)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=" Item not found"
        ) 
    
@app.put("/sitios/{id}",response_model=ContentCheckWebsite | Website)
def modificar_sitio(id:UUID, sitio_modificado: ContentCheckWebsite | Website):
    for index, sitio in enumerate(sitios_db):
        if sitio.id == id:
            sitios_db[index] = sitio_modificado
            return sitio_modificado

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=" Item not found"
        )
    
@app.patch("/sitios/{id}", response_model=ContentCheckWebsite | Website)
def modificar_algo_de_sitio(id: UUID, sitio_modificado: SitioUpdate):
    for index, sitio in enumerate(sitios_db):
        if sitio.id == id:
            # 1. Extraemos SOLO los datos que el usuario mandó en el JSON (excluye los no seteados)
            update_data = sitio_modificado.model_dump(exclude_unset=True)
            
            # 2. Creamos una copia del sitio existente, actualizando solo con los datos nuevos
            sitio_actualizado = sitio.model_copy(update=update_data)
            
            # 3. Guardamos la versión actualizada en nuestra "base de datos"
            sitios_db[index] = sitio_actualizado
            
            return sitio_actualizado

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Item not found"
    )
    
@app.post("/sitios/verificar", status_code=status.HTTP_202_ACCEPTED)
def monitorear_sitios(background_tasks: BackgroundTasks):
    monitor = Monitor(sitios_db)
    background_tasks.add_task(monitor.ejecutar_chequeo_paralelo)
    
    return {"mensaje": "Chequeo de sitios iniciado en segundo plano. Consulte los resultados usando GET /sitios"}
    
    