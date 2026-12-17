import pandas as pd

# Mesma ordem e mesmos nomes de coluna do dataset usado no treino
ATRIBUTOS = [
    "profile pic",
    "nums/length username",
    "fullname words",
    "nums/length fullname",
    "name==username",
    "description length",
    "external URL",
    "private",
    "#posts",
    "#followers",
    "#follows",
]


def _proporcao_digitos(texto):
    """Proporção de dígitos no texto, com 2 casas como no dataset."""
    if not texto:
        return 0.0
    digitos = sum(caractere.isdigit() for caractere in texto)
    return round(digitos / len(texto), 2)


class PreProcessador:

    @staticmethod
    def limpa_usuario(usuario):
        """Tira o @ do começo e os espaços, deixando só o nome de usuário."""
        return usuario.strip().lstrip("@")

    @staticmethod
    def calcula_atributos(form):
        """Transforma os dados do perfil, como a pessoa vê no Instagram,
        nos 11 atributos que o modelo espera."""
        usuario = PreProcessador.limpa_usuario(form.usuario)
        nome = form.nome.strip()

        # Considero o nome "igual ao @" ignorando maiúsculas e espaços
        nome_compacto = nome.lower().replace(" ", "")
        nome_igual = int(bool(nome_compacto) and nome_compacto == usuario.lower())

        return {
            "profile pic": int(form.tem_foto),
            "nums/length username": _proporcao_digitos(usuario),
            "fullname words": len(nome.split()),
            "nums/length fullname": _proporcao_digitos(nome),
            "name==username": nome_igual,
            "description length": len(form.bio),
            "external URL": int(form.tem_link),
            "private": int(form.privado),
            "#posts": form.publicacoes,
            "#followers": form.seguidores,
            "#follows": form.seguindo,
        }

    @staticmethod
    def preparar_form(form):
        """Devolve um DataFrame de uma linha pronto para o pipeline."""
        atributos = PreProcessador.calcula_atributos(form)
        return pd.DataFrame([atributos], columns=ATRIBUTOS)
