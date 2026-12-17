from sklearn.metrics import accuracy_score, precision_score, recall_score


class Avaliador:

    @staticmethod
    def avaliar(modelo, X_teste, y_teste):
        """Calcula acurácia, precisão e recall da classe "falso" (1)."""
        previsoes = modelo.predict(X_teste)
        return {
            "acuracia": accuracy_score(y_teste, previsoes),
            # zero_division=0: um modelo que nunca prevê "falso" fica com precisão 0
            "precisao": precision_score(y_teste, previsoes, zero_division=0),
            "recall": recall_score(y_teste, previsoes, zero_division=0),
        }
