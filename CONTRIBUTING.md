# Como contribuir e estado do projeto

Este arquivo explica o que já foi feito, o que planejamos e como trabalhar no repositório.
Se discordar de algo, comente ou edite: as decisões em aberto estão no fim.

## O que já está feito

- Estrutura do repositório (pastas `ontologia/`, `importador/`, `consultas/`, `relatorio/`).
- Script `importador/baixar_dados.py`, que baixa uma temporada do StatsBomb Open Data
  (partidas, escalações e eventos). Testado com a Copa América 2024: 32 partidas.
- `.gitignore` configurado para não versionar os dados baixados (`dados/`).

## Recorte do trabalho

Seguindo a devolutiva do professor ("cobrir a fase de implementação com dados importados"
e "focar no desempenho no futebol em algum aspecto específico"), a proposta é focar em
**finalizações e xG**.

| Fica | Sai (trabalho futuro) |
|---|---|
| Partida, equipe, jogador | Faltas e cartões (QC5) |
| Escalação (titulares e posição) | Substituições (QC2) |
| Finalização: parte do corpo, resultado, xG | |
| Gol e assistência | |

Questões de competência mantidas: QC1, QC3, QC4, QC6, QC7, QC8 e QC9.

## Fluxo de implementação

```
StatsBomb (JSON) → importador em Python (rdflib) → Turtle → base de triplas → consultas SPARQL
                          ↑
          vocabulário gerado pelo Tonto (exportação gUFO)
```

1. Modelar a ontologia em Tonto, validar e exportar para OWL (gUFO).
2. Escrever o importador, que lê os JSON do StatsBomb e gera as instâncias usando esse vocabulário.
3. Carregar o resultado numa base de triplas.
4. Escrever uma consulta SPARQL para cada questão de competência, em `consultas/`.
5. Relatório no formato CEUR e apresentação.

## Como rodar

Requisitos: Python 3, VS Code com a extensão **Tonto** (publicador `nemo-ufes`).

```bash
git clone https://github.com/MiguelZMurad/ontologia-futebol.git
cd ontologia-futebol
python3 importador/baixar_dados.py 223 282   # Copa América 2024, a menor, boa para testes
```

## Convenções

- Rode `git pull` antes de começar a trabalhar e antes de dar `push`, para evitar conflitos.
- Mensagens de commit em português, curtas e no imperativo
  (ex.: "Modela finalização e resultado").
- Nunca commitar a pasta `dados/`: os dados são sempre recriados pelo script.
- Arquivos `.tonto` e `.ttl` gerados ficam em `ontologia/`.

## Decisões em aberto

- [ ] **Campeonato.** Sugestão: Copa do Mundo 2022 (64 partidas, ~175 MB).
      Alternativa: Premier League 2015/16 (380 partidas, ~1 GB), com números por jogador
      mais confiáveis para análise de desempenho. Como o script recebe o campeonato como
      parâmetro, dá para desenvolver com a Copa América 2024 e trocar depois.
- [ ] **Base de triplas.** O professor citou o Stardog, que exige licença.
      Sugestão: GraphDB Free ou Apache Jena Fuseki. Confirmar com o professor.
- [ ] **Recorte.** Concorda com finalizações e xG, e com as QCs mantidas?
