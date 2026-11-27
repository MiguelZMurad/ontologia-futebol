"""Baixa uma temporada do StatsBomb Open Data para dados/<competicao>_<temporada>/.

Uso:
    python3 importador/baixar_dados.py <competition_id> <season_id>

Exemplos:
    python3 importador/baixar_dados.py 43 106    # Copa do Mundo 2022
    python3 importador/baixar_dados.py 223 282   # Copa América 2024 (a menor, boa para testes)

Dados: StatsBomb Open Data, https://github.com/statsbomb/open-data
"""
import json
import os
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"


def baixar(url, destino):
    """Baixa um arquivo, pulando se ele já existir (permite retomar downloads)."""
    if os.path.exists(destino):
        return
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    temporario = destino + ".parcial"
    urllib.request.urlretrieve(url, temporario)
    os.replace(temporario, destino)


def main(comp, temp):
    pasta = f"dados/{comp}_{temp}"
    baixar(f"{BASE}/matches/{comp}/{temp}.json", f"{pasta}/partidas.json")

    with open(f"{pasta}/partidas.json", encoding="utf-8") as f:
        partidas = json.load(f)

    for i, p in enumerate(partidas, 1):
        mid = p["match_id"]
        baixar(f"{BASE}/lineups/{mid}.json", f"{pasta}/escalacoes/{mid}.json")
        baixar(f"{BASE}/events/{mid}.json", f"{pasta}/eventos/{mid}.json")
        casa = p["home_team"]["home_team_name"]
        fora = p["away_team"]["away_team_name"]
        print(f"[{i}/{len(partidas)}] {casa} x {fora}")

    print(f"Pronto: {len(partidas)} partidas em {pasta}/")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        main(sys.argv[1], sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)