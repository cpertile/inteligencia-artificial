from __future__ import annotations

import copy
import heapq
import math
import random
from collections import deque

from lights_out import (
    aplicar_clique,
    chave,
    contar_zeros,
    objetivo,
    sucessores,
)


def _reconstruir_caminho(
    pai: dict[tuple[tuple[int, ...], ...], tuple[tuple[tuple[int, ...], ...], tuple[int, int]]],
    k_meta: tuple[tuple[int, ...], ...],
    k_ini: tuple[tuple[int, ...], ...],
) -> list[tuple[int, int]]:
    acoes: list[tuple[int, int]] = []
    atual = k_meta
    while atual != k_ini:
        anterior, acao = pai[atual]
        acoes.append(acao)
        atual = anterior
    acoes.reverse()
    return acoes


def busca_largura(inicial: list[list[int]]) -> list[tuple[int, int]] | None:
    k0 = chave(inicial)
    if objetivo(inicial):
        return []
    fila: deque[list[list[int]]] = deque([inicial])
    visitados = {k0}
    pai: dict[
        tuple[tuple[int, ...], ...],
        tuple[tuple[tuple[int, ...], ...], tuple[int, int]],
    ] = {}
    while fila:
        at = fila.popleft()
        for acao, prox in sucessores(at):
            kp = chave(prox)
            if kp in visitados:
                continue
            visitados.add(kp)
            pai[kp] = (chave(at), acao)
            if objetivo(prox):
                return _reconstruir_caminho(pai, kp, k0)
            fila.append(prox)
    return None


def busca_profundidade(inicial: list[list[int]]) -> list[tuple[int, int]] | None:
    k0 = chave(inicial)
    if objetivo(inicial):
        return []
    pilha: list[list[list[int]]] = [inicial]
    visitados = {k0}
    pai: dict[
        tuple[tuple[int, ...], ...],
        tuple[tuple[tuple[int, ...], ...], tuple[int, int]],
    ] = {}
    while pilha:
        at = pilha.pop()
        k_at = chave(at)
        for acao, prox in sucessores(at):
            kp = chave(prox)
            if kp in visitados:
                continue
            visitados.add(kp)
            pai[kp] = (k_at, acao)
            if objetivo(prox):
                return _reconstruir_caminho(pai, kp, k0)
            pilha.append(prox)
    return None


def busca_gulosa(inicial: list[list[int]]) -> list[tuple[int, int]] | None:
    k0 = chave(inicial)
    if objetivo(inicial):
        return []
    contador = 0
    heap: list[tuple[int, int, tuple[tuple[int, ...], ...]]] = []
    tabuleiros: dict[tuple[tuple[int, ...], ...], list[list[int]]] = {
        k0: copy.deepcopy(inicial)
    }
    heapq.heappush(heap, (contar_zeros(inicial), contador, k0))
    contador += 1
    visitados: set[tuple[tuple[int, ...], ...]] = set()
    pai: dict[
        tuple[tuple[int, ...], ...],
        tuple[tuple[tuple[int, ...], ...], tuple[int, int]],
    ] = {}
    while heap:
        _, _, k = heapq.heappop(heap)
        if k in visitados:
            continue
        visitados.add(k)
        at = tabuleiros[k]
        if objetivo(at):
            return _reconstruir_caminho(pai, k, k0)
        for acao, prox in sucessores(at):
            kp = chave(prox)
            if kp in visitados:
                continue
            if kp not in tabuleiros:
                tabuleiros[kp] = prox
                pai[kp] = (k, acao)
                heapq.heappush(heap, (contar_zeros(prox), contador, kp))
                contador += 1
    return None


def busca_a_estrela(inicial: list[list[int]]) -> list[tuple[int, int]] | None:
    k0 = chave(inicial)
    if objetivo(inicial):
        return []
    tabuleiros: dict[tuple[tuple[int, ...], ...], list[list[int]]] = {
        k0: copy.deepcopy(inicial)
    }
    g: dict[tuple[tuple[int, ...], ...], int] = {k0: 0}
    pai: dict[
        tuple[tuple[int, ...], ...],
        tuple[tuple[tuple[int, ...], ...], tuple[int, int]],
    ] = {}
    contador = 0
    heap: list[tuple[int, int, tuple[tuple[int, ...], ...]]] = []
    heapq.heappush(heap, (contar_zeros(inicial), contador, k0))
    contador += 1
    while heap:
        f_antigo, _, k = heapq.heappop(heap)
        at = tabuleiros[k]
        gk = g[k]
        if f_antigo != gk + contar_zeros(at):
            continue
        if objetivo(at):
            return _reconstruir_caminho(pai, k, k0)
        for acao, prox in sucessores(at):
            kp = chave(prox)
            tentativa = gk + 1
            if tentativa >= g.get(kp, 10**9):
                continue
            g[kp] = tentativa
            pai[kp] = (k, acao)
            tabuleiros[kp] = prox
            heapq.heappush(heap, (tentativa + contar_zeros(prox), contador, kp))
            contador += 1
    return None


def subida_colina(
    inicial: list[list[int]],
    max_passos: int = 5000,
) -> list[tuple[int, int]] | None:
    atual = copy.deepcopy(inicial)
    caminho: list[tuple[int, int]] = []
    for _ in range(max_passos):
        if objetivo(atual):
            return caminho
        h_at = contar_zeros(atual)
        melhor_prox: list[list[int]] | None = None
        melhor_h = h_at
        melhor_acao: tuple[int, int] | None = None
        for acao, prox in sucessores(atual):
            hz = contar_zeros(prox)
            if hz < melhor_h:
                melhor_h = hz
                melhor_prox = prox
                melhor_acao = acao
        if melhor_prox is None or melhor_acao is None:
            return None
        atual = melhor_prox
        caminho.append(melhor_acao)
    return caminho if objetivo(atual) else None


def recozimento_simulado(
    inicial: list[list[int]],
    temperatura_inicial: float = 2.0,
    temperatura_minima: float = 1e-3,
    alpha: float = 0.99,
    passos_por_temperatura: int = 200,
    seed: int | None = None,
) -> list[tuple[int, int]] | None:
    if seed is not None:
        random.seed(seed)
    n = len(inicial)
    atual = copy.deepcopy(inicial)
    melhor = copy.deepcopy(atual)
    movimentos_melhor: list[tuple[int, int]] = []
    movimentos_atual: list[tuple[int, int]] = []
    T = temperatura_inicial
    while T > temperatura_minima:
        for _ in range(passos_por_temperatura):
            if objetivo(melhor):
                return movimentos_melhor
            i = random.randrange(n)
            j = random.randrange(n)
            candidato = aplicar_clique(atual, i, j)
            e_at = contar_zeros(atual)
            e_novo = contar_zeros(candidato)
            delta = e_novo - e_at
            if delta <= 0 or random.random() < math.exp(-delta / max(T, 1e-12)):
                atual = candidato
                movimentos_atual.append((i, j))
                if contar_zeros(atual) < contar_zeros(melhor):
                    melhor = copy.deepcopy(atual)
                    movimentos_melhor = list(movimentos_atual)
        T *= alpha
    return movimentos_melhor if objetivo(melhor) else None
