profissao(cassia, artista).
profissao(marcos, programador).
profissao(ana, pesquisadora).
profissao(fabiano, atleta).
profissao(silvio, professor).

gosta(cassia, musica).
gosta(marcos, tecnologia).
gosta(ana, ciencia).
gosta(fabiano, esportes).
gosta(silvio, literatura).

gosta_de(P1, P2) :-
    gosta(P1, Interesse),
    gosta(P2, Interesse),
    P1 \= P2.

feliz(P) :-
    gosta_de(P, Q),
    gosta_de(Q, P).
