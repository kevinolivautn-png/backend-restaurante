from pydantic import BaseModel, Field

# Esquema para CREAR/RECIBIR datos (Input)
class PedidoCreate(BaseModel):
    mesa: int = Field(ge=1, le=12, description="Número de mesa (1 al 12)")
    comida: str = Field(min_length=3, description="Nombre del plato")
    cantidad: int = Field(gt=0, description="Cantidad de platos")
    comentario: str | None = None

# Esquema para DEVOLVER datos (Output)
# Agregamos el ID, porque al devolver el dato la base de datos ya le puso ID.
class PedidoResponse(PedidoCreate):
    id: int

    class Config:
        from_attributes = True # Esto permite que Pydantic lea datos de SQLAlchemy