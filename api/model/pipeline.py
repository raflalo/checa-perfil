import pickle


class Pipeline:

    @staticmethod
    def carrega_pipeline(path):
        """Carrega o pipeline (escalonador + modelo) salvo pelo notebook.

        Só carregue arquivos .pkl de fonte confiável: o pickle pode executar
        código na hora de abrir.
        """
        with open(path, "rb") as arquivo:
            return pickle.load(arquivo)
