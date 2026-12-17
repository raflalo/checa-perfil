import os
import tempfile

# Os testes usam um banco temporário para não mexer no histórico de verdade.
# Precisa ser definido antes de importar o pacote model.
os.environ["CHECA_PERFIL_DB"] = os.path.join(tempfile.mkdtemp(), "teste.sqlite3")
