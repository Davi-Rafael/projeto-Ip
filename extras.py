# Constantes novas: hub, salas secretas e gemas.
# O Constantes.py original NÃO muda (o PORTAIS de lá deixa de ser usado; o Main importa o daqui).

# (nome, coluna, linha, liberado, destino)
PORTAIS = [
    ("Castelo", 8, 4, True, "castelo"),
    ("Labirinto", 18, 4, True, "labirinto"),   # libera ao concluir o castelo
    ("Futuro", 28, 4, True, "futuro"),         # libera ao concluir o labirinto
    ("TO COME", 18, 10, False, None),
]

# 9 gemas: 3 em cada área, em (coluna, linha) do mapa de cada fase
GEMAS_POSICOES = {
    "castelo":   [(7, 13), (10, 21), (43, 27)],   # a 1ª fica no quarto do rei (só abre com a senha)
    "labirinto": [(9, 3), (15, 11), (26, 7)],
    "futuro":    [(3, 3), (44, 3), (23, 28)],     # cantos da arena (a arena tem 47x30 casas)
}

# entradas secretas no hub: letra no MAPA_HUB -> (sala, casa onde o jogador volta ao sair)
SEGREDOS_HUB = {
    "x": ("moxxie", (1, 7)),     # parede rachada à esquerda
    "y": ("relogio", (35, 12)),  # parede rachada no canto de baixo à direita
}

# mesmo tamanho do labirinto (37x15) para caber na janela
# '#' parede | 'o' pilar | 'x' e 'y' = paredes rachadas (entradas secretas)
MAPA_HUB = [
    "#####################################",
    "#...................................#",
    "#..o.............................o..#",
    "#...................................#",
    "#...................................#",
    "#...................................#",
    "#............o.........o............#",
    "x...................................#",
    "#............o.........o............#",
    "#...................................#",
    "#...................................#",
    "#...................................#",
    "#..o.............................o..y",
    "#...................................#",
    "#####################################",
]
