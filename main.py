from fastapi import FastAPI, HTTPException, Depends
import schemas
from sqlalchemy.orm import Session # <--- Importante para el tipo de dato
import models # <--- Tu archivo models.py
from database import engine, SessionLocal # <--- Tu archivo database.py
from fastapi.middleware.cors import CORSMiddleware

# 1. ESTA ES LA MAGIA: Crea el archivo restaurante.db y las tablas automáticamente
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Restaurante UTN - Sistema de Pedidos",
    description="API para gestión de comandas. Permite crear, listar y eliminar pedidos.",
    version="2.0.1"
)
# --- CONFIGURACIÓN DE SEGURIDAD (CORS) ---
# Definimos quién tiene permiso para hablar con este Backend.
# ["*"] significa "TODOS" (Cualquier página web puede entrar).
# En un trabajo real, acá pondrías solo el dominio de tu empresa (ej: "google.com").
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,     # La lista de invitados
    allow_credentials=True,
    allow_methods=["*"],       # Permitir todos los métodos (GET, POST, PUT, DELETE)
    allow_headers=["*"],       # Permitir todos los encabezados
)

# 2. DEPENDENCIA (El "Mozo" temporal)
# Esta función se encarga de abrir y cerrar la conexión con la base de datos
# cada vez que llega un pedido.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def leer_raiz():
    return {"mensaje": "Bienvenido al Restaurante UTN"}

# --- GET MEJORADO (Con Filtro de Mesa) ---
# Agregamos "mesa" como parámetro opcional. 
# Si no lo mandan, vale None (nulo).
@app.get("/pedidos")
def listar_pedidos(mesa: int | None = None, db: Session = Depends(get_db)):
    
    # 1. Preparamos la consulta base (SELECT * FROM pedidos)
    query = db.query(models.PedidoDB)

    # 2. Si el usuario nos mandó un número de mesa, agregamos el filtro WHERE
    if mesa is not None:
        query = query.filter(models.PedidoDB.mesa == mesa)

    # 3. Ejecutamos la consulta y devolvemos el resultado
    return query.all()

# --- RUTA MODIFICADA: GUARDAR PEDIDO (POST) ---
@app.post("/pedidos")
def crear_pedido(pedido: schemas.PedidoCreate, db: Session = Depends(get_db)):
   # 1. Creamos el modelo de Base de Datos (PedidoDB) usando los datos que llegaron
    nuevo_pedido = models.PedidoDB(
        mesa=pedido.mesa,
        comida=pedido.comida,
        cantidad=pedido.cantidad,
        comentario=pedido.comentario
    )
    
    # 2. Agregamos a la "zona de espera" de la base de datos
    db.add(nuevo_pedido)

    # 3. Confirmamos los cambios (Guardar definitivamente)
    db.commit()

    # 4. Refrescamos el objeto para que venga con el ID nuevo generado
    db.refresh(nuevo_pedido)

    return nuevo_pedido


# --- PUT (ACTUALIZAR) ---
@app.put("/pedidos/{id_pedido}")
def actualizar_pedido(id_pedido: int, pedido_actualizado: schemas.PedidoCreate, db: Session = Depends(get_db)):
    # 1. BUSCAR (SELECT * FROM pedidos WHERE id = id_pedido)
    # .filter(...) es el "WHERE" de SQL
    # .first() significa "dame el primero que encuentres"
    pedido_existente = db.query(models.PedidoDB).filter(models.PedidoDB.id == id_pedido).first()

    # 2. VALIDAR
    if pedido_existente is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")

    # 3. ACTUALIZAR CAMPOS
    pedido_existente.mesa = pedido_actualizado.mesa
    pedido_existente.comida = pedido_actualizado.comida
    pedido_existente.cantidad = pedido_actualizado.cantidad
    pedido_existente.comentario = pedido_actualizado.comentario

    # 4. CONFIRMAR CAMBIOS
    db.commit()
    
    # 5. REFRESCAR (para devolver el dato actualizado)
    db.refresh(pedido_existente)
    
    return pedido_existente

# --- DELETE (BORRAR) ---
@app.delete("/pedidos/{id_pedido}")
def borrar_pedido(id_pedido: int, db: Session = Depends(get_db)):
    # 1. BUSCAR
    pedido_existente = db.query(models.PedidoDB).filter(models.PedidoDB.id == id_pedido).first()

    # 2. VALIDAR
    if pedido_existente is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")

    # 3. BORRAR Y CONFIRMAR
    db.delete(pedido_existente)
    db.commit()

    return {"mensaje": "Pedido eliminado"}

