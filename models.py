from sqlalchemy import Column, Integer, String
from database import Base

# Esta clase define LA TABLA en la base de datos
class PedidoDB(Base):
    __tablename__ = "pedidos" # Nombre de la tabla en SQL

    # Definimos las columnas
    id = Column(Integer, primary_key=True, index=True) # ID único (1, 2, 3...)
    mesa = Column(Integer)
    comida = Column(String)
    cantidad = Column(Integer)
    comentario = Column(String, nullable=True) # Puede estar vacío