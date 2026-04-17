from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    algos = ["bfs", "dfs", "gulosa", "astar", "hc", "sa"]
    sizes = [2, 3, 5, 7, 10]

    def timeout_for(n: int, algo: str) -> float | None:
        if algo in ("hc", "sa"):
            return 180.0
        if n <= 3:
            return 180.0
        if algo == "bfs" and n >= 5:
            return 25.0
        if n == 5:
            return 120.0 if algo in ("dfs", "astar", "gulosa") else 180.0
        if n in (7, 10):
            if algo in ("dfs", "gulosa", "astar"):
                return 25.0
            if algo == "bfs":
                return 12.0
            return 180.0
        return 120.0

    print("algo\tn\ttempo_s\tpassos\tachou\tobs")
    for algo in algos:
        for n in sizes:
            to = timeout_for(n, algo)
            cmd = [
                sys.executable,
                str(ROOT / "experimentos.py"),
                "--n",
                str(n),
                "--algo",
                algo,
                "--inicial",
                "zeros",
                "--seed",
                "42",
            ]
            obs = ""
            try:
                assert to is not None
                p = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    cwd=str(ROOT),
                    timeout=to,
                )
                out = (p.stdout or "") + (p.stderr or "")
                if p.returncode != 0:
                    print(f"{algo}\t{n}\t-\t-\tFalse\terro rc={p.returncode}")
                    continue
                tempo = passos = achou = ""
                for line in out.splitlines():
                    if line.startswith("tempo_s"):
                        tempo = line.split(None, 1)[1].strip()
                    elif line.startswith("passos"):
                        passos = line.split(None, 1)[1].strip()
                    elif line.startswith("achou_solucao"):
                        achou = line.split(None, 1)[1].strip()
                if tempo == "" and "Timeout" in out:
                    obs = "timeout"
                print(f"{algo}\t{n}\t{tempo}\t{passos}\t{achou}\t{obs}".rstrip())
            except subprocess.TimeoutExpired:
                print(f"{algo}\t{n}\t>{to:.0f}s\t—\tFalse\ttimeout")


if __name__ == "__main__":
    main()
