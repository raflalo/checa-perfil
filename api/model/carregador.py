import pandas as pd


class Carregador:

    @staticmethod
    def carregar_dados(caminho):
        """Lê um CSV (caminho local ou URL) e devolve um DataFrame."""
        return pd.read_csv(caminho)
