# Ontologia de Finalizações no Futebol

Ontologia de referência em Tonto (OntoUML) sobre finalizações, gols e assistências
em partidas de futebol, com grafo de conhecimento populado a partir de dados reais.
Trabalho da disciplina Ontologias e Grafos de Conhecimento (UFES, 2026/2).

Autores: Miguel Murad e Gustavo Penna

## Estrutura

- `ontologia/` — modelo Tonto e exportação gUFO (.ttl)
- `importador/` — scripts que baixam os dados e geram as triplas RDF
- `consultas/` — consultas SPARQL das questões de competência
- `relatorio/` — relatório no formato CEUR

## Dados

Os dados de partidas vêm do [StatsBomb Open Data](https://github.com/statsbomb/open-data).
Eles não são versionados neste repositório: para baixá-los, rode

    python3 importador/baixar_dados.py <competition_id> <season_id>

Por exemplo, `python3 importador/baixar_dados.py 43 106` baixa a Copa do Mundo de 2022.

## Convenções

- Rode `git pull` antes de começar a trabalhar e antes de dar `push`.
- Mensagens de commit em português, curtas e no imperativo (ex.: "Modela finalização e resultado").
- Nunca commitar a pasta `dados/`: os dados são sempre recriados pelo script.

## Base de triplas (Apache Jena Fuseki)

Requisitos: Java 21 ou mais novo.

1. Baixe e descompacte o Fuseki fora do repositório:

   ```bash
   mkdir -p ~/ferramentas && cd ~/ferramentas
   wget https://dlcdn.apache.org/jena/binaries/apache-jena-fuseki-6.3.0.tar.gz
   tar xzf apache-jena-fuseki-6.3.0.tar.gz
   ```

2. Inicie o servidor com a base `futebol` (deixe este terminal aberto):

   ```bash
   cd ~/ferramentas/apache-jena-fuseki-6.3.0
   ./fuseki-server --mem --update /futebol
   ```

3. Carregue um arquivo Turtle em outro terminal:

   ```bash
   curl -X POST -H "Content-Type: text/turtle" \
     --data-binary @arquivo.ttl http://localhost:3030/futebol/data
   ```

4. Faça consultas em http://localhost:3030 (botão "query" da base `futebol`).

## Base de triplas (Apache Jena Fuseki)

Requisitos: Java 21 ou mais novo.

1. Baixe e descompacte o Fuseki fora do repositório:

   ```bash
   mkdir -p ~/ferramentas && cd ~/ferramentas
   wget https://dlcdn.apache.org/jena/binaries/apache-jena-fuseki-6.3.0.tar.gz
   tar xzf apache-jena-fuseki-6.3.0.tar.gz
   ```

2. Inicie o servidor com a base `futebol` (deixe este terminal aberto):

   ```bash
   cd ~/ferramentas/apache-jena-fuseki-6.3.0
   ./fuseki-server --mem --update /futebol
   ```

3. Carregue um arquivo Turtle em outro terminal:

   ```bash
   curl -X POST -H "Content-Type: text/turtle" \
     --data-binary @arquivo.ttl http://localhost:3030/futebol/data
   ```

4. Faça consultas em http://localhost:3030 (botão "query" da base `futebol`).

## Base de triplas (Apache Jena Fuseki)

Requisitos: Java 21 ou mais novo.

1. Baixe e descompacte o Fuseki fora do repositório:

   ```bash
   mkdir -p ~/ferramentas && cd ~/ferramentas
   wget https://dlcdn.apache.org/jena/binaries/apache-jena-fuseki-6.3.0.tar.gz
   tar xzf apache-jena-fuseki-6.3.0.tar.gz
   ```

2. Inicie o servidor com a base `futebol` (deixe este terminal aberto):

   ```bash
   cd ~/ferramentas/apache-jena-fuseki-6.3.0
   ./fuseki-server --mem --update /futebol
   ```

3. Carregue um arquivo Turtle em outro terminal:

   ```bash
   curl -X POST -H "Content-Type: text/turtle" \
     --data-binary @arquivo.ttl http://localhost:3030/futebol/data
   ```

4. Faça consultas em http://localhost:3030 (botão "query" da base `futebol`).
