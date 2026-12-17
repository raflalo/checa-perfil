import hashlib
import hmac
import os

# Valor só para rodar localmente. Em produção a chave deve vir da variável de ambiente.
CHAVE_DESENVOLVIMENTO = "chave-local-de-desenvolvimento"


def pseudonimiza(usuario):
    """Gera o HMAC-SHA256 do @ para guardar no histórico sem o @ em texto puro.

    Uso HMAC (com chave) e não SHA-256 puro porque, sem chave, daria para
    calcular o hash de uma lista de @s conhecidos e descobrir quem foi analisado.
    """
    chave = os.environ.get("CHECA_PERFIL_CHAVE", CHAVE_DESENVOLVIMENTO).encode()
    return hmac.new(chave, usuario.lower().encode(), hashlib.sha256).hexdigest()
