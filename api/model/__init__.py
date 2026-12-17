import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from model.base import Base
from model.analise import Analise
from model.avaliador import Avaliador
from model.carregador import Carregador
from model.pipeline import Pipeline
from model.preprocessador import PreProcessador
from model.seguranca import pseudonimiza

PASTA_API = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# O caminho pode ser trocado por variável de ambiente (os testes usam um banco temporário)
db_path = os.environ.get("CHECA_PERFIL_DB", os.path.join(PASTA_API, "database", "db.sqlite3"))
os.makedirs(os.path.dirname(db_path), exist_ok=True)

engine = create_engine(f"sqlite:///{db_path}", echo=False)
Session = sessionmaker(bind=engine)

Base.metadata.create_all(engine)
