"""Resume uma temporada baixada do StatsBomb: o que existe nas finalizações e escalações.
Uso: python3 importador/explorar.py dados/43_106
"""
import collections
import glob
import json
import sys


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def main(pasta):
    partidas = carregar(f"{pasta}/partidas.json")
    print(f"Partidas: {len(partidas)}")

    resultados = collections.Counter()
    partes_corpo = collections.Counter()
    tipos = collections.Counter()
    periodos = collections.Counter()
    total = com_passe = assistencias = 0
    xg_total = 0.0

    for arq in glob.glob(f"{pasta}/eventos/*.json"):
        eventos = carregar(arq)
        por_id = {e["id"]: e for e in eventos}
        for e in eventos:
            if e["type"]["name"] != "Shot":
                continue
            s = e["shot"]
            total += 1
            periodos[e["period"]] += 1
            resultados[s["outcome"]["name"]] += 1
            partes_corpo[s["body_part"]["name"]] += 1
            tipos[s["type"]["name"]] += 1
            xg_total += s.get("statsbomb_xg", 0)
            passe = por_id.get(s.get("key_pass_id"))
            if passe:
                com_passe += 1
                if passe["pass"].get("goal_assist"):
                    assistencias += 1

    print(f"Finalizações: {total} (xG somado: {xg_total:.1f})")
    print(f"  com passe que originou o chute: {com_passe}; assistências para gol: {assistencias}")
    for nome, cont in [("Resultado", resultados), ("Parte do corpo", partes_corpo),
                       ("Tipo", tipos), ("Período", periodos)]:
        print(f"\n{nome}:")
        for valor, n in cont.most_common():
            print(f"  {valor}: {n}")

    jogadores, titulares, posicoes = set(), 0, collections.Counter()
    for arq in glob.glob(f"{pasta}/escalacoes/*.json"):
        for equipe in carregar(arq):
            for j in equipe["lineup"]:
                jogadores.add(j["player_id"])
                for p in j["positions"]:
                    posicoes[p["position"]] += 1
                    if p["start_reason"] == "Starting XI":
                        titulares += 1
    print(f"\nJogadores distintos: {len(jogadores)}; titularidades: {titulares}")
    print(f"Posições distintas: {len(posicoes)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/43_106")