from __future__ import annotations

import copy
import heapq
import math
import random
from dataclasses import dataclass

OBJETIVO = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]


@dataclass
class Estado:
    tabuleiro: list[list[int]]


@dataclass
class Nodo:
    pai: Nodo | None
    custo: int
    profundidade: int
    estado: Estado | None


def chave_tabuleiro(estado: Estado) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(row) for row in estado.tabuleiro)


def posicoes_objetivo() -> dict[int, tuple[int, int]]:
    pos: dict[int, tuple[int, int]] = {}
    for i in range(3):
        for j in range(3):
            v = OBJETIVO[i][j]
            if v != 0:
                pos[v] = (i, j)
    return pos


POS_OBJ = posicoes_objetivo()


def h_manhattan(estado: Estado) -> int:
    t = estado.tabuleiro
    s = 0
    for i in range(3):
        for j in range(3):
            v = t[i][j]
            if v == 0:
                continue
            ti, tj = POS_OBJ[v]
            s += abs(i - ti) + abs(j - tj)
    return s


def h(estado: Estado) -> int:
    return h_manhattan(estado)


def teste_objetivo(noh: Nodo) -> bool:
    if noh.estado is None:
        return False
    return noh.estado.tabuleiro == OBJETIVO


def solucao(noh: Nodo) -> list[Nodo]:
    resultado: list[Nodo] = [noh]
    while noh.pai is not None:
        noh = noh.pai
        resultado.append(noh)
    resultado.reverse()
    return resultado


def expansao(noh: Nodo) -> list[Nodo]:
    if noh.estado is None:
        return []
    t = noh.estado.tabuleiro
    zi = zj = -1
    for i in range(3):
        for j in range(3):
            if t[i][j] == 0:
                zi, zj = i, j
                break
        if zi != -1:
            break
    vizinhos: list[Nodo] = []
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ni, nj = zi + di, zj + dj
        # Ignora movimentos que saem do tabuleiro.
        if not (0 <= ni < 3 and 0 <= nj < 3):
            continue
        novo_tab = copy.deepcopy(t)
        novo_tab[zi][zj], novo_tab[ni][nj] = novo_tab[ni][nj], novo_tab[zi][zj]
        filho = Nodo(
            pai=noh,
            custo=noh.custo + 1,
            profundidade=noh.profundidade + 1,
            estado=Estado(tabuleiro=novo_tab),
        )
        vizinhos.append(filho)
    return vizinhos


def vizinhos_estado(estado: Estado) -> list[Estado]:
    t = estado.tabuleiro
    zi = zj = -1
    for i in range(3):
        for j in range(3):
            if t[i][j] == 0:
                zi, zj = i, j
                break
        if zi != -1:
            break
    out: list[Estado] = []
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ni, nj = zi + di, zj + dj
        if not (0 <= ni < 3 and 0 <= nj < 3):
            continue
        novo_tab = copy.deepcopy(t)
        novo_tab[zi][zj], novo_tab[ni][nj] = novo_tab[ni][nj], novo_tab[zi][zj]
        out.append(Estado(tabuleiro=novo_tab))
    return out


def simulated_annealing(
    estado_inicial: Estado,
    temperatura_inicial: float = 2.0,
    temperatura_minima: float = 1e-3,
    alpha: float = 0.99,
    passos_por_temperatura: int = 200,
    seed: int | None = None,
) -> tuple[Estado, int, bool]:
    if seed is not None:
        random.seed(seed)
    atual = Estado(tabuleiro=copy.deepcopy(estado_inicial.tabuleiro))
    e_atual = h_manhattan(atual)
    melhor = Estado(tabuleiro=copy.deepcopy(atual.tabuleiro))
    e_melhor = e_atual
    if e_melhor == 0:
        return melhor, 0, True
    T = temperatura_inicial
    while T > temperatura_minima:
        for _ in range(passos_por_temperatura):
            opts = vizinhos_estado(atual)
            if not opts:
                break
            candidato = random.choice(opts)
            e_novo = h_manhattan(candidato)
            delta = e_novo - e_atual
            if delta <= 0 or random.random() < math.exp(-delta / max(T, 1e-12)):
                atual = candidato
                e_atual = e_novo
                if e_atual < e_melhor:
                    e_melhor = e_atual
                    melhor = Estado(tabuleiro=copy.deepcopy(atual.tabuleiro))
            if e_melhor == 0:
                return melhor, 0, True
        T *= alpha
    ok = melhor.tabuleiro == OBJETIVO
    return melhor, e_melhor, ok


def busca_a_estrela(estado_inicial: Estado) -> list[Nodo] | None:
    raiz = Nodo(pai=None, custo=0, profundidade=0, estado=estado_inicial)
    g_melhor: dict[tuple[tuple[int, ...], ...], int] = {chave_tabuleiro(estado_inicial): 0}
    contador = 0
    heap: list[tuple[int, int, Nodo]] = []
    # A* usa f(n) = g(n) + h(n).
    f0 = raiz.custo + h(estado_inicial)
    heapq.heappush(heap, (f0, contador, raiz))
    contador += 1

    while heap:
        _, __, noh = heapq.heappop(heap)
        if noh.estado is None:
            continue
        k = chave_tabuleiro(noh.estado)
        # Descarta entrada antiga da heap quando ja existe g melhor para o mesmo estado.
        if noh.custo != g_melhor.get(k, -1):
            continue
        if teste_objetivo(noh):
            return solucao(noh)
        for filho in expansao(noh):
            if filho.estado is None:
                continue
            k2 = chave_tabuleiro(filho.estado)
            g2 = filho.custo
            # So atualiza se encontrou caminho estritamente melhor ate o estado.
            if g2 >= g_melhor.get(k2, 10**9):
                continue
            g_melhor[k2] = g2
            f2 = g2 + h(filho.estado)
            heapq.heappush(heap, (f2, contador, filho))
            contador += 1
    return None


def busca_gulosa(estado_inicial: Estado) -> list[Nodo] | None:
    raiz = Nodo(pai=None, custo=0, profundidade=0, estado=estado_inicial)
    visitados: set[tuple[tuple[int, ...], ...]] = set()
    contador = 0
    heap: list[tuple[int, int, Nodo]] = []
    # Gulosa prioriza apenas h(n), sem considerar g(n).
    heapq.heappush(heap, (h_manhattan(estado_inicial), contador, raiz))
    contador += 1

    while heap:
        _, __, noh = heapq.heappop(heap)
        if noh.estado is None:
            continue
        k = chave_tabuleiro(noh.estado)
        # Evita reexpandir estados ja processados.
        if k in visitados:
            continue
        visitados.add(k)
        if teste_objetivo(noh):
            return solucao(noh)
        for filho in expansao(noh):
            if filho.estado is None:
                continue
            k2 = chave_tabuleiro(filho.estado)
            if k2 in visitados:
                continue
            heapq.heappush(heap, (h_manhattan(filho.estado), contador, filho))
            contador += 1
    return None


if __name__ == "__main__":
    estado_inicial = Estado(tabuleiro=[[1, 2, 3], [5, 0, 6], [4, 7, 8]])
    print("A* (f = g + h Manhattan)")
    caminho = busca_a_estrela(estado_inicial)
    if caminho:
        print("passos:", len(caminho) - 1)
        for n in caminho:
            for row in n.estado.tabuleiro:
                print(row)
            print()
    else:
        print("sem solucao")
    print("Gulosa (prioridade = h Manhattan)")
    caminho_g = busca_gulosa(estado_inicial)
    if caminho_g:
        print("passos:", len(caminho_g) - 1)
        for n in caminho_g:
            for row in n.estado.tabuleiro:
                print(row)
            print()
    else:
        print("sem solucao")
    print("Simulated annealing (minimiza h Manhattan)")
    final_sa, e_sa, ok_sa = simulated_annealing(estado_inicial, seed=42)
    print("energia final (melhor h):", e_sa, "| objetivo:", ok_sa)
    for row in final_sa.tabuleiro:
        print(row)
    print()
