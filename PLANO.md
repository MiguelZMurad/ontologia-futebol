# Plano de trabalho

Resumo do que já foi feito e do caminho que estou propondo para o trabalho.
A ideia é alinharmos antes de seguir: se concordar, ou se quiser mudar algo,
as decisões em aberto estão no fim.

## O que já está feito

- Estrutura do repositório (pastas `ontologia/`, `importador/`, `consultas/`, `relatorio/`).
- Script `importador/baixar_dados.py`, que baixa uma temporada do StatsBomb Open Data
  (partidas, escalações e eventos). Testado com a Copa América 2024: 32 partidas.

## Proposta de recorte

O professor pediu para "cobrir a fase de implementação com dados importados" e sugeriu
"focar no desempenho no futebol em algum aspecto específico". Minha proposta é focar em
**finalizações e xG**, que é a parte mais rica dos dados do StatsBomb.

| Fica | Sai (trabalho futuro) |
|---|---|
| Partida, equipe, jogador | Faltas e cartões (QC5) |
| Escalação (titulares e posição) | Substituições (QC2) |
| Finalização: parte do corpo, resultado, xG | |
| Gol e assistência | |

Com isso, mantemos as QC1, QC3, QC4, QC6, QC7, QC8 e QC9.

## Como implementar

```
StatsBomb (JSON) → importador em Python (rdflib) → Turtle → base de triplas → consultas SPARQL
                          ↑
          vocabulário gerado pelo Tonto (exportação gUFO)
```

1. Modelar a ontologia em Tonto, validar e exportar para OWL (gUFO).
2. Escrever o importador, que lê os JSON do StatsBomb e gera as instâncias com esse vocabulário.
3. Carregar o resultado numa base de triplas.
4. Escrever uma consulta SPARQL para cada questão de competência, em `consultas/`.
5. Relatório no formato CEUR e apresentação.

## Decisões em aberto

- [ ] **Recorte.** Concorda em focar em finalizações e xG, com essas QCs?
- [ ] **Campeonato.** Sugestão: Copa do Mundo 2022 (64 partidas, ~175 MB), leve e conhecida.
      Alternativa: Premier League 2015/16 (380 partidas, ~1 GB), com números por jogador
      mais confiáveis para análise de desempenho. Como o script recebe o campeonato como
      parâmetro, dá para desenvolver com a Copa América 2024 e trocar depois.
- [ ] **Base de triplas.** O professor citou o Stardog, que exige licença.
      Sugestão: GraphDB Free ou Apache Jena Fuseki. Vale confirmar com o professor.
