nota(joao, 5.0).
nota(maria, 6.0).
nota(joana, 8.0).
nota(mariana, 9.0).
nota(cleuza, 8.5).
nota(jose, 6.5).
nota(joaquim, 4.5).
nota(mara, 4.0).
nota(mary, 10.0).

situacao(Estudante, aprovado) :-
    nota(Estudante, N),
    N >= 7.0.

situacao(Estudante, recuperacao) :-
    nota(Estudante, N),
    N >= 5.0,
    N < 7.0.

situacao(Estudante, reprovado) :-
    nota(Estudante, N),
    N < 5.0.
