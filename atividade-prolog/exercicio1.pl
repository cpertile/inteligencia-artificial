pessoa(joao).
pessoa(pedro).
pessoa(maria).
pessoa(eu).

animal(tom).
animal(passaro).
animal(peixe).
animal(minhoca).

gato(tom).
passaro(passaro).
peixe(peixe).
minhoca(minhoca).

possui(joao, passaro).
possui(pedro, peixe).
possui(maria, minhoca).
possui(eu, tom).

amigo_base(eu, tom).

amigo(X, Y) :- amigo_base(X, Y).
amigo(X, Y) :- amigo_base(Y, X).

gosta(A, minhoca) :- passaro(A).
gosta(A, peixe) :- gato(A).
gosta(A, passaro) :- gato(A).
gosta(P, A) :- pessoa(P), amigo(P, A).

pode_comer(tom, X) :- gosta(tom, X), \+ pessoa(X).
