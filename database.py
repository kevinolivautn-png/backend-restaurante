from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# 1. Definimos el nombre del archivo de la base de datos
SQLALCHEMY_DATABASE_URL = "sqlite:///./restaurante.db"

# 2. Creamos el "Motor" (Engine) que maneja la conexión
# (check_same_thread=False es necesario solo para SQLite)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 3. Creamos la "Sesión" (es como abrir una conexión temporal)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Creamos la "Base" para nuestros modelos
# Todos los modelos de tablas que creemos van a heredar de acá
Base = declarative_base()