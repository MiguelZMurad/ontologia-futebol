"""Gera as triplas RDF (Turtle) do grafo de conhecimento a partir das tabelas extraídas.

Lê os CSVs gerados por extrair.py e escreve grafo/<pasta>.ttl usando o vocabulário
da ontologia exportada pelo Tonto (ontologia/futebol.ttl).

Uso: python3 importador/gerar_triplas.py dados/43_106

Não depende de bibliotecas externas: o Turtle é escrito diretamente.
"""
import csv
import json
import os
import sys

ONTO = "https://github.com/MiguelZMurad/ontologia-futebol/ontologia/futebol#"
DADOS = "https://github.com/MiguelZMurad/ontologia-futebol/dados/"

# --- Conversões dos valores do StatsBomb para os enums da ontologia ---

POSICAO = {
    "Goalkeeper": "Goleiro",
    "Right Back": "Lateral", "Left Back": "Lateral",
    "Right Wing Back": "Lateral", "Left Wing Back": "Lateral",
    "Center Back": "Zagueiro", "Right Center Back": "Zagueiro", "Left Center Back": "Zagueiro",
    "Center Defensive Midfield": "Volante", "Right Defensive Midfield": "Volante",
    "Left Defensive Midfield": "Volante",
    "Center Midfield": "Meia", "Right Center Midfield": "Meia", "Left Center Midfield": "Meia",
    "Right Midfield": "Meia", "Left Midfield": "Meia",
    "Center Attacking Midfield": "Meia", "Right Attacking Midfield": "Meia",
    "Left Attacking Midfield": "Meia",
    "Right Wing": "Ponta", "Left Wing": "Ponta",
    "Center Forward": "Atacante", "Right Center Forward": "Atacante",
    "Left Center Forward": "Atacante", "Secondary Striker": "Atacante",
}

FASE = {
    "Group Stage": "FaseDeGrupos",
    "Round of 16": "Oitavas",
    "Quarter-finals": "Quartas",
    "Semi-finals": "Semifinal",
    "3rd Place Final": "DisputaDeTerceiro",
    "Final": "Final",
}

TEMPO = {
    "1": "PrimeiroTempo",
    "2": "SegundoTempo",
    "3": "PrimeiraProrrogacao",
    "4": "SegundaProrrogacao",
}


def texto(valor):
    """Literal de texto em Turtle, com escape de aspas e barras."""
    v = str(valor).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{v}"'


def numero(valor):
    return f'"{valor}"^^xsd:decimal'


def ler(pasta, nome):
    with open(f"{pasta}/processado/{nome}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def contar_objetos(o):
    """Conta os objetos de uma lista Turtle "a, b, c", ignorando vírgulas dentro de textos."""
    n, dentro = 1, False
    for i, ch in enumerate(o):
        if ch == '"' and (i == 0 or o[i - 1] != "\\"):
            dentro = not dentro
        elif ch == "," and not dentro:
            n += 1
    return n


class Escritor:
    """Acumula as triplas agrupadas por sujeito e escreve o arquivo Turtle."""

    def __init__(self):
        self.blocos = []
        self.triplas = 0

    def sujeito(self, iri, tipos, props):
        linhas = [f"{iri} a {', '.join(tipos)}"]
        self.triplas += len(tipos)
        for p, o in props:
            if o is None or o == "":
                continue
            linhas.append(f"    {p} {o}")
            self.triplas += contar_objetos(o)
        self.blocos.append(" ;\n".join(linhas) + " .\n")

    def salvar(self, caminho, cabecalho):
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(cabecalho)
            f.write("\n".join(self.blocos))


def main(pasta):
    partidas = ler(pasta, "partidas")
    equipes = {e["equipe_id"]: e["nome"] for e in ler(pasta, "equipes")}
    jogadores = {j["jogador_id"]: j for j in ler(pasta, "jogadores")}
    escalacoes = ler(pasta, "escalacoes")
    finalizacoes = ler(pasta, "finalizacoes")

    with open(f"{pasta}/partidas.json", encoding="utf-8") as f:
        meta = json.load(f)[0]
    nome_comp = f"{meta['competition']['competition_name']} {meta['season']['season_name']}"
    id_comp = os.path.basename(pasta.rstrip("/"))

    w = Escritor()

    # --- Competição ---
    w.sujeito(f"d:competicao_{id_comp}", ["of:Competicao"], [
        ("rdfs:label", texto(nome_comp)),
        ("of:Competicao.nomeCompeticao", texto(nome_comp)),
        ("of:Competicao.hasEventProperPartPartida", ", ".join(f"d:partida_{p['partida_id']}" for p in partidas)),
    ])

    # --- Seleções ---
    jogos_mandante, jogos_visitante = {}, {}
    for p in partidas:
        jogos_mandante.setdefault(p["casa_id"], []).append(p["partida_id"])
        jogos_visitante.setdefault(p["fora_id"], []).append(p["partida_id"])
    for eid, nome in equipes.items():
        w.sujeito(f"d:selecao_{eid}", ["of:Selecao"], [
            ("rdfs:label", texto(nome)),
            ("of:Selecao.nomeSelecao", texto(nome)),
            ("of:Selecao.jogouComoMandante",
             ", ".join(f"d:partida_{x}" for x in jogos_mandante.get(eid, [])) or None),
            ("of:Selecao.jogouComoVisitante",
             ", ".join(f"d:partida_{x}" for x in jogos_visitante.get(eid, [])) or None),
        ])

    # --- Partidas (com suas partes: atuações e finalizações) ---
    atuacoes_por_partida, final_por_partida = {}, {}
    for e in escalacoes:
        atuacoes_por_partida.setdefault(e["partida_id"], []).append(
            f"d:atuacao_{e['partida_id']}_{e['jogador_id']}")
    for f in finalizacoes:
        final_por_partida.setdefault(f["partida_id"], []).append(f"d:finalizacao_{f['finalizacao_id']}")

    for p in partidas:
        pid = p["partida_id"]
        rotulo = f"{equipes[p['casa_id']]} {p['gols_casa']} x {p['gols_fora']} {equipes[p['fora_id']]}"
        w.sujeito(f"d:partida_{pid}", ["of:Partida"], [
            ("rdfs:label", texto(rotulo)),
            ("of:Partida.data", f'"{p["data"]}"^^xsd:date'),
            ("of:Partida.fase", f"of:Fase.{FASE[p['fase']]}"),
            ("of:Partida.golsMandante", numero(p["gols_casa"])),
            ("of:Partida.golsVisitante", numero(p["gols_fora"])),
            ("of:Partida.hasEventProperPartAtuacao", ", ".join(atuacoes_por_partida.get(pid, [])) or None),
            ("of:Partida.hasEventProperPartFinalizacao", ", ".join(final_por_partida.get(pid, [])) or None),
        ])

    # --- Pessoas (jogadores) e convocações ---
    convocacoes = sorted({(e["jogador_id"], e["equipe_id"]) for e in escalacoes})
    atuou, finalizou, assistiu = {}, {}, {}
    for e in escalacoes:
        atuou.setdefault(e["jogador_id"], []).append(f"d:atuacao_{e['partida_id']}_{e['jogador_id']}")
    for f in finalizacoes:
        finalizou.setdefault(f["jogador_id"], []).append(f"d:finalizacao_{f['finalizacao_id']}")
        if f["assistencia"] == "True":
            # A assistência é a participação do passador no gol (não é um evento à parte).
            assistiu.setdefault(f["passador_id"], []).append(f"d:finalizacao_{f['finalizacao_id']}")

    for jid in sorted({j for j, _ in convocacoes}, key=int):
        j = jogadores[jid]
        nome = j["apelido"] or j["nome"]
        # Os dois tipos são declarados para que as consultas funcionem mesmo sem inferência.
        w.sujeito(f"d:pessoa_{jid}", ["of:Jogador", "of:Pessoa"], [
            ("rdfs:label", texto(nome)),
            ("of:Pessoa.nomePessoa", texto(nome)),
            ("of:Pessoa.atuou", ", ".join(atuou.get(jid, [])) or None),
            ("of:Pessoa.finalizou", ", ".join(finalizou.get(jid, [])) or None),
            ("of:Pessoa.assistiu", ", ".join(assistiu.get(jid, [])) or None),
        ])
    for jid, eid in convocacoes:
        w.sujeito(f"d:convocacao_{jid}_{eid}", ["of:Convocacao"], [
            ("of:Convocacao.mediatesJogador", f"d:pessoa_{jid}"),
            ("of:Convocacao.mediatesSelecao", f"d:selecao_{eid}"),
        ])

    # --- Atuações ---
    for e in escalacoes:
        w.sujeito(f"d:atuacao_{e['partida_id']}_{e['jogador_id']}", ["of:Atuacao"], [
            ("of:Atuacao.titular", f'"{"true" if e["titular"] == "True" else "false"}"^^xsd:boolean'),
            ("of:Atuacao.posicao", f"of:Posicao.{POSICAO[e['posicao_inicial']]}"),
        ])

    # --- Finalizações e gols ---
    for f in finalizacoes:
        gol = f["resultado"] == "Gol"
        autor = jogadores[f["jogador_id"]]
        nome_autor = autor["apelido"] or autor["nome"]
        rotulo = f"{nome_autor} {f['minuto']}' ({f['resultado']})"
        w.sujeito(f"d:finalizacao_{f['finalizacao_id']}",
                  ["of:Gol", "of:Finalizacao"] if gol else ["of:Finalizacao"], [
            ("rdfs:label", texto(rotulo)),
            ("of:Finalizacao.minuto", numero(f["minuto"])),
            ("of:Finalizacao.tempo", f"of:TempoDeJogo.{TEMPO[f['periodo']]}"),
            ("of:Finalizacao.tipo", f"of:TipoFinalizacao.{f['tipo']}"),
            ("of:Finalizacao.parteDoCorpo", f"of:ParteDoCorpo.{f['parte_do_corpo']}"),
            ("of:Finalizacao.resultado", None if gol else f"of:ResultadoFinalizacao.{f['resultado']}"),
            ("of:Finalizacao.xg", numero(f["xg"])),
        ])

    cabecalho = (
        f"# Instâncias geradas por importador/gerar_triplas.py a partir de {pasta}.\n"
        "# Dados: StatsBomb Open Data (https://github.com/statsbomb/open-data).\n\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
        f"@prefix of: <{ONTO}> .\n"
        f"@prefix d: <{DADOS}> .\n\n"
    )
    saida = f"grafo/{id_comp}.ttl"
    w.salvar(saida, cabecalho)
    print(f"{w.triplas} triplas escritas em {saida}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/43_106")