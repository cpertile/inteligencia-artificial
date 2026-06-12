joga(joao, league_of_legends).
joga(maria, league_of_legends).
joga(joel, fortnite).
joga(joel, minecraft).

participa(joao, dragoes_digitais).
participa(maria, dragoes_digitais).
participa(joel, pixel_masters).

treina(carlos, league_of_legends).
treina(ana_paula, minecraft).
treina(pedro, fortnite).

trabalha(pedro, pixel_masters).
trabalha(ana_paula, dragoes_digitais).
trabalha(carlos, dragoes_digitais).

treinado(Jogador, Treinador) :-
    joga(Jogador, Jogo),
    treina(Treinador, Jogo),
    participa(Jogador, Equipe),
    trabalha(Treinador, Equipe).

associado(Pessoa, Equipe) :- participa(Pessoa, Equipe).
associado(Pessoa, Equipe) :- trabalha(Pessoa, Equipe).
