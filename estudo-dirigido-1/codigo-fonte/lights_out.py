from __future__ import annotations

import copy
import random


def tabuleiro_todos_zeros(n: int) -> list[list[int]]:
    return [[0 for _ in range(n)] for _ in range(n)]


def tabuleiro_aleatorio(n: int, seed: int | None = None) -> list[list[int]]:
    if seed is not None:
        random.seed(seed)
    return [[random.randint(0, 1) for _ in range(n)] for _ in range(n)]


def chave(tab: list[list[int]]) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(row) for row in tab)


def objetivo(tab: list[list[int]]) -> bool:
    return all(c == 1 for row in tab for c in row)


def contar_zeros(tab: list[list[int]]) -> int:
    return sum(1 for row in tab for c in row if c == 0)


def aplicar_clique(tab: list[list[int]], i: int, j: int) -> list[list[int]]:
    n = len(tab)
    novo = copy.deepcopy(tab)
    for di, dj in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        ni, nj = i + di, j + dj
        if 0 <= ni < n and 0 <= nj < n:
            novo[ni][nj] = 1 - novo[ni][nj]
    return novo


def sucessores(tab: list[list[int]]) -> list[tuple[tuple[int, int], list[list[int]]]]:
    n = len(tab)
    saida: list[tuple[tuple[int, int], list[list[int]]]] = []
    for i in range(n):
        for j in range(n):
            saida.append(((i, j), aplicar_clique(tab, i, j)))
    return saida


def imprimir(tab: list[list[int]]) -> None:
    for row in tab:
        print(" ".join(str(x) for x in row))


if __name__ == "__main__":
    n = 3
    t = tabuleiro_todos_zeros(n)
    print("inicial (tudo zero):")
    imprimir(t)
    print("objetivo?", objetivo(t))
    t2 = aplicar_clique(t, 1, 1)
    print("apos clique no centro:")
    imprimir(t2)
