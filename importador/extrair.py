"""Extrai do StatsBomb as tabelas usadas pelo grafo de conhecimento.

Lê os JSON baixados por baixar_dados.py e gera CSVs limpos em <pasta>/processado/:
  partidas.csv, equipes.csv, jogadores.csv, escalacoes.csv, finalizacoes.csv

Decisões aplicadas aqui:
  - finalizações de disputa de pênaltis (período 5) ficam de fora;
  - o resultado do StatsBomb (8 valores) é agrupado em 4 categorias;
  - "assistencia" só é verdadeira quando o passe que originou o chute resultou em gol.

Uso: python3 importador/extrair.py dados/43_106
"""
import csv
import glob
import json
import os
import sys

PERIODO_DISPUTA_PENALTIS = 5

RESULTADO = {
    "Goal": "Gol",
    "Saved": "Defendida",
    "Saved to Post": "Defendida",
    "Saved Off Target": "Defendida",
    "Blocked": "Bloqueada",
    "Off T": "ParaFora",
    "Wayward": "ParaFora",
    "Post": "ParaFora",
}

PARTE_DO_CORPO = {
    "Right Foot": "PeDireito",
    "Left Foot": "PeEsquerdo",
    "Head": "Cabeca",
    "Other": "Outra",
}

TIPO = {
    "Open Play": "JogadaCorrida",
    "Penalty": "Penalti",
    "Free Kick": "CobrancaDeFalta",
    "Corner": "Escanteio",
}


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def salvar(caminho, campos, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print(f"  {os.path.basename(caminho)}: {len(linhas)} linhas")


def main(pasta):
    saida = f"{pasta}/processado"
    os.makedirs(saida, exist_ok=True)

    # --- Partidas e equipes ---
    partidas, equipes = [], {}
    for p in carregar(f"{pasta}/partidas.json"):
        casa, fora = p["home_team"], p["away_team"]
        equipes[casa["home_team_id"]] = casa["home_team_name"]
        equipes[fora["away_team_id"]] = fora["away_team_name"]
        partidas.append({
            "partida_id": p["match_id"],
            "data": p["match_date"],
            "fase": p["competition_stage"]["name"],
            "estadio": (p.get("stadium") or {}).get("name", ""),
            "casa_id": casa["home_team_id"],
            "fora_id": fora["away_team_id"],
            "gols_casa": p["home_score"],
            "gols_fora": p["away_score"],
        })

    # --- Jogadores e escalações ---
    jogadores, escalacoes = {}, []
    for arq in glob.glob(f"{pasta}/escalacoes/*.json"):
        partida_id = int(os.path.basename(arq).split(".")[0])
        for equipe in carregar(arq):
            for j in equipe["lineup"]:
                jogadores[j["player_id"]] = {
                    "jogador_id": j["player_id"],
                    "nome": j["player_name"],
                    "apelido": j.get("player_nickname") or "",
                    "pais": (j.get("country") or {}).get("name", ""),
                }
                posicoes = j["positions"]
                if not posicoes:
                    continue  # relacionado, mas não entrou em campo
                titular = posicoes[0]["start_reason"] == "Starting XI"
                escalacoes.append({
                    "partida_id": partida_id,
                    "equipe_id": equipe["team_id"],
                    "jogador_id": j["player_id"],
                    "numero_camisa": j.get("jersey_number", ""),
                    "titular": titular,
                    "posicao_inicial": posicoes[0]["position"],
                })

    # --- Finalizações ---
    finalizacoes, ignoradas = [], 0
    for arq in glob.glob(f"{pasta}/eventos/*.json"):
        partida_id = int(os.path.basename(arq).split(".")[0])
        eventos = carregar(arq)
        por_id = {e["id"]: e for e in eventos}
        for e in eventos:
            if e["type"]["name"] != "Shot":
                continue
            if e["period"] == PERIODO_DISPUTA_PENALTIS:
                ignoradas += 1
                continue
            s = e["shot"]
            passe = por_id.get(s.get("key_pass_id"))
            finalizacoes.append({
                "finalizacao_id": e["id"],
                "partida_id": partida_id,
                "equipe_id": e["team"]["id"],
                "jogador_id": e["player"]["id"],
                "periodo": e["period"],
                "minuto": e["minute"],
                "segundo": e["second"],
                "xg": round(s.get("statsbomb_xg", 0.0), 4),
                "parte_do_corpo": PARTE_DO_CORPO[s["body_part"]["name"]],
                "tipo": TIPO[s["type"]["name"]],
                "resultado": RESULTADO[s["outcome"]["name"]],
                "resultado_statsbomb": s["outcome"]["name"],
                "passe_id": passe["id"] if passe else "",
                "passador_id": passe["player"]["id"] if passe else "",
                "assistencia": bool(passe and passe["pass"].get("goal_assist")),
                "x": e["location"][0],
                "y": e["location"][1],
            })

    print(f"Tabelas geradas em {saida}/:")
    salvar(f"{saida}/partidas.csv", list(partidas[0].keys()), partidas)
    salvar(f"{saida}/equipes.csv", ["equipe_id", "nome"],
           [{"equipe_id": k, "nome": v} for k, v in sorted(equipes.items())])
    salvar(f"{saida}/jogadores.csv", ["jogador_id", "nome", "apelido", "pais"],
           sorted(jogadores.values(), key=lambda j: j["jogador_id"]))
    salvar(f"{saida}/escalacoes.csv", list(escalacoes[0].keys()), escalacoes)
    salvar(f"{saida}/finalizacoes.csv", list(finalizacoes[0].keys()), finalizacoes)

    # --- Conferência: gols das finalizações x placar oficial ---
    gols_placar = sum(p["gols_casa"] + p["gols_fora"] for p in partidas)
    gols_finalizacao = sum(f["resultado"] == "Gol" for f in finalizacoes)
    print(f"\nFinalizações de disputa de pênaltis ignoradas: {ignoradas}")
    print(f"Gols no placar: {gols_placar} | gols vindos de finalizações: {gols_finalizacao}"
          f" | diferença (gols contra): {gols_placar - gols_finalizacao}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/43_106")