from __future__ import annotations

import argparse
import time

from buscas import (
    busca_a_estrela,
    busca_gulosa,
    busca_largura,
    busca_profundidade,
    recozimento_simulado,
    subida_colina,
)
from lights_out import tabuleiro_aleatorio, tabuleiro_todos_zeros

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=3)
    p.add_argument(
        "--algo",
        choices=["bfs", "dfs", "gulosa", "astar", "hc", "sa"],
        default="bfs",
    )
    p.add_argument("--inicial", choices=["zeros", "aleatorio"], default="zeros")
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    n = args.n
    if args.inicial == "zeros":
        tab = tabuleiro_todos_zeros(n)
    else:
        tab = tabuleiro_aleatorio(n, seed=args.seed)
    t0 = time.perf_counter()
    if args.algo == "bfs":
        sol = busca_largura(tab)
    elif args.algo == "dfs":
        sol = busca_profundidade(tab)
    elif args.algo == "gulosa":
        sol = busca_gulosa(tab)
    elif args.algo == "astar":
        sol = busca_a_estrela(tab)
    elif args.algo == "hc":
        sol = subida_colina(tab)
    else:
        sol = recozimento_simulado(tab, seed=args.seed)
    t1 = time.perf_counter()
    passos = len(sol) if sol else None
    achou = sol is not None
    print("n", n, "algo", args.algo, "inicial", args.inicial)
    print("tempo_s", round(t1 - t0, 6))
    print("achou_solucao", achou)
    print("passos", passos)


if __name__ == "__main__":
    main()
