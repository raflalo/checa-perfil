# Checa Perfil

MVP da sprint Qualidade de Software, Segurança e Sistemas Inteligentes (pós-graduação em Engenharia de Software, PUC-Rio).

O Checa Perfil estima se um perfil do Instagram é falso a partir de dados que aparecem na própria página do perfil: foto, nome de usuário, nome, bio, link, número de publicações, seguidores e seguindo. O modelo foi treinado no Google Colab e é usado por uma aplicação full stack (API em Flask + front em HTML, CSS e JavaScript).

- Notebook no Colab: [abrir no Colab](https://colab.research.google.com/github/raflalo/checa-perfil/blob/main/notebook/checa_perfil.ipynb)
- Vídeo de apresentação: LINK_DO_VIDEO

## Estrutura

```
checa-perfil/
├── data/                  # dataset usado no notebook (carregado por URL)
├── notebook/              # notebook do Colab: análise, treino, avaliação e exportação do modelo
├── api/
│   ├── app.py             # rotas da API
│   ├── model/             # banco, carga do modelo, pré-processamento, avaliação e pseudonimização
│   ├── schemas/           # validação de entrada e formato das respostas
│   ├── MachineLearning/   # modelo exportado (.pkl) e conjunto de teste usado no PyTest
│   └── tests/             # testes automatizados
└── front/                 # interface web
```

## Como rodar a API

Requisitos: Python 3.12 ou superior (o numpy da versão usada não instala em versões anteriores).

Na pasta `api`, crie e ative um ambiente virtual.

### macOS e Linux

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
cd api
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Instale as dependências e rode:

```bash
pip install -r requirements.txt
python app.py
```

A API fica em `http://127.0.0.1:5001` e a documentação (Swagger) em `http://127.0.0.1:5001/openapi/swagger`. O banco SQLite do histórico é criado sozinho na primeira execução, em `api/database/`.

Usei a porta 5001 porque no macOS a 5000 costuma estar ocupada pelo AirPlay.

### Variáveis de ambiente (opcionais)

| Variável | Para que serve | Padrão |
|---|---|---|
| `CHECA_PERFIL_CHAVE` | chave do HMAC usado para pseudonimizar o @ | uma chave de desenvolvimento, só para rodar localmente |
| `MODELO_PATH` | arquivo do modelo que a API carrega | `MachineLearning/pipelines/checa_perfil_pipeline.pkl` |
| `CHECA_PERFIL_DB` | caminho do banco SQLite | `api/database/db.sqlite3` |

## Como abrir o front

Com a API rodando, abra o arquivo `front/index.html` no navegador. Os botões "Exemplo: perfil suspeito" e "Exemplo: perfil real" preenchem o formulário para um teste rápido, mas todos os campos podem ser alterados.

## Testes

Com o ambiente virtual ativo, na pasta `api`:

```bash
pytest -v
```

São três arquivos:

- `test_modelo.py`: avalia o modelo no conjunto de teste separado no notebook (que o modelo não viu no treino) e exige acurácia, precisão e recall da classe "falso" de pelo menos 0,80. Os limites e o motivo de cada um estão comentados no arquivo.
- `test_preprocessador.py`: testa o cálculo dos atributos a partir dos dados do perfil, com classes de equivalência e valores limite.
- `test_api.py`: testa as rotas, a validação de entrada e se o histórico não guarda o @.

Para ver o teste do modelo barrando um modelo pior, rode com o `modelo_ruim.pkl`, um modelo que sempre responde a mesma classe:

```bash
MODELO_PATH=MachineLearning/pipelines/modelo_ruim.pkl pytest -v tests/test_modelo.py
```

Os três testes falham, que é o esperado.

## Modelo

No notebook comparei KNN, Árvore de Classificação, Naive Bayes e SVM, com os dados originais, padronizados e normalizados, usando pipelines e validação cruzada. Depois otimizei os hiperparâmetros com GridSearch. O escolhido foi uma árvore de decisão, com 93,3% de acurácia média na validação cruzada (10 partes) e, no conjunto de teste, 87,8% de acurácia, 87,1% de precisão e 88,4% de recall na classe "falso".

O modelo é carregado uma vez quando a API sobe. Para trocar de modelo basta mudar `MODELO_PATH`, mas o novo modelo só deve ir para a aplicação se passar no `test_modelo.py`.

O `.pkl` foi gerado com o scikit-learn 1.9.1, a mesma versão do `requirements.txt`. Com outra versão ele pode não abrir.

## Segurança

A reflexão completa está na seção 13 do notebook. Em resumo, o que foi aplicado:

- **Minimização de dados:** o nome e a bio são usados só para calcular os atributos e não são gravados.
- **Pseudonimização:** o @ é guardado como HMAC-SHA256, com a chave fora do código. Sem a chave não dá para descobrir quais perfis foram analisados testando uma lista de @s.
- **Validação de entrada:** todos os campos têm limites no schema (números não negativos, @ no formato do Instagram, bio de até 150 caracteres). Entrada inválida volta com erro 422.
- **Banco:** o acesso é feito pelo SQLAlchemy, com consultas parametrizadas.
- **Modelo:** só carregue `.pkl` de fonte confiável, porque o pickle pode executar código ao abrir.
- **Uso responsável:** o resultado é uma estimativa. A tela avisa que ele não deve ser usado como única prova para denunciar ou bloquear alguém.

## Dataset

*Instagram fake spammer genuine accounts*, publicado no Kaggle por Bakhshandeh: https://www.kaggle.com/datasets/free4ever1/instagram-fake-spammer-genuine-accounts

Copiei os arquivos `train.csv` e `test.csv` para a pasta `data/` (como `instagram_train.csv` e `instagram_test.csv`) para o notebook carregar por URL sem precisar de login no Kaggle. O dataset tem 696 perfis rotulados (metade falsos e metade reais) e não tem nenhum identificador dos perfis, só números.
