
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from threading import Lock
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Servicio Web PWA de Boletos", version="2.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

lock = Lock()
RESERVA_SEGUNDOS = 30
boletos = {}

class Configuracion(BaseModel):
    total: int = Field(ge=1, le=200)

class Reserva(BaseModel):
    cliente: str = Field(min_length=1, max_length=60)
    boleto: str = Field(min_length=2, max_length=20)

class Compra(BaseModel):
    cliente: str = Field(min_length=1, max_length=60)
    boleto: str = Field(min_length=2, max_length=20)

def ahora():
    return datetime.now(timezone.utc)

def crear_boletos(total):
    boletos.clear()
    for i in range(1, total + 1):
        boletos[f"B{i}"] = {"estado":"DISPONIBLE","cliente":None,"expira":None}

def limpiar_expiradas():
    t = ahora()
    for info in boletos.values():
        if info["estado"] == "APARTADO" and info["expira"] and t >= info["expira"]:
            info["estado"] = "DISPONIBLE"
            info["cliente"] = None
            info["expira"] = None

def serializar(bid, info):
    return {
        "id": bid,
        "estado": info["estado"],
        "cliente": info["cliente"],
        "expira": info["expira"].isoformat() if info["expira"] else None
    }

crear_boletos(5)

@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.get("/manifest.json")
def manifest():
    return FileResponse(BASE_DIR / "static" / "manifest.json", media_type="application/manifest+json")

@app.get("/service-worker.js")
def sw():
    return FileResponse(
        BASE_DIR / "static" / "service-worker.js",
        media_type="application/javascript",
        headers={"Service-Worker-Allowed": "/"}
    )

@app.get("/api/boletos")
def listar():
    with lock:
        limpiar_expiradas()
        return {
            "total": len(boletos),
            "reserva_segundos": RESERVA_SEGUNDOS,
            "boletos": [serializar(k,v) for k,v in boletos.items()]
        }

@app.post("/api/configurar", status_code=201)
def configurar(datos: Configuracion):
    with lock:
        crear_boletos(datos.total)
        return {"mensaje": f"Sistema reiniciado con {datos.total} boletos", "total": datos.total}

@app.post("/api/reservas", status_code=201)
def apartar(datos: Reserva):
    bid = datos.boleto.upper()
    cliente = datos.cliente.strip()
    with lock:
        limpiar_expiradas()
        if bid not in boletos:
            raise HTTPException(404, "Boleto inexistente")
        info = boletos[bid]
        if info["estado"] != "DISPONIBLE":
            raise HTTPException(409, f"{bid} ya esta {info['estado']} por {info['cliente']}")
        info["estado"] = "APARTADO"
        info["cliente"] = cliente
        info["expira"] = ahora() + timedelta(seconds=RESERVA_SEGUNDOS)
        return {"mensaje": f"{bid} apartado por {cliente}", "boleto": serializar(bid, info)}

@app.post("/api/compras")
def comprar(datos: Compra):
    bid = datos.boleto.upper()
    cliente = datos.cliente.strip()
    with lock:
        limpiar_expiradas()
        if bid not in boletos:
            raise HTTPException(404, "Boleto inexistente")
        info = boletos[bid]
        if not (info["estado"] == "APARTADO" and info["cliente"] == cliente):
            raise HTTPException(409, f"{cliente} no tiene apartado {bid}")
        info["estado"] = "VENDIDO"
        info["expira"] = None
        return {"mensaje": f"{bid} vendido a {cliente}", "boleto": serializar(bid, info)}

@app.delete("/api/reservas/{boleto_id}")
def cancelar(boleto_id: str, cliente: str):
    bid = boleto_id.upper()
    cliente = cliente.strip()
    with lock:
        limpiar_expiradas()
        if bid not in boletos:
            raise HTTPException(404, "Boleto inexistente")
        info = boletos[bid]
        if not (info["estado"] == "APARTADO" and info["cliente"] == cliente):
            raise HTTPException(409, f"{cliente} no puede cancelar {bid}")
        info["estado"] = "DISPONIBLE"
        info["cliente"] = None
        info["expira"] = None
        return {"mensaje": f"{bid} disponible nuevamente", "boleto": serializar(bid, info)}

@app.get("/api/salud")
def salud():
    return {"estado":"OK","servicio":"PWA Boletos","hora":ahora().isoformat()}
