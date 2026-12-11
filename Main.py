import pygame
import math
from Constantes import cores, Tamanho, Fps, Velocidade, Margem, MAPA, SAIDA, INICIO_HUB
# constantes novas: hub, salas secretas e gemas.
# configuração do hub e dos cristais centralizada neste módulo.

# (nome, coluna, linha, liberado, destino)
PORTAIS = [
    ("Idade media", 18, 4, True, "castelo"),
    ("Pré-história", 8, 4, True, "labirinto"),   # 
    ("Futuro", 28, 4, True, "futuro"),         # 
    ("Nexus", 18, 10, False, "nexus"),
]

# 9 gemas: 3 em cada área, em (coluna, linha) do mapa de cada fase
GEMAS_POSICOES = {
    "castelo":   [(7, 13), (10, 21), (43, 27)],   # a 1ª fica no quarto do rei (só abre com a senha)
    "labirinto": [(9, 3), (15, 11), (26, 7)],
    "futuro":    [(3, 3), (44, 3), (23, 28)],     # cantos da arena (a arena tem 47x30 casas)
}

# entradas secretas no hub: letra no mapa_hub -> (sala, casa onde o jogador volta ao sair)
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

from Classes import CriarPersonagemLabirinto, Coletavel, Inimigo
from castelo import Castelo, SALA_QUARTO, quebrar_texto
from nexus import Nexus
from gemas import Gema
from hub import Hub
from futuro import Futuro
from segredos import SalaSecreta, SalaPosJogo, desenhar_entrada
import os
import random

PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde o main.py está

pygame.init()
LARGURA, ALTURA = len(MAPA[0]) * Tamanho, len(MAPA) * Tamanho  # tela do tamanho do mapa
janela = pygame.display.set_mode((LARGURA, ALTURA))
# o jogo continua desenhando na resolução original, mesmo em tela cheia
tela = pygame.Surface((LARGURA, ALTURA)).convert()
tela_cheia = False


def alternar_tela_cheia():
    global janela, tela_cheia
    novo_modo = not tela_cheia
    try:
        janela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN) if novo_modo else pygame.display.set_mode((LARGURA, ALTURA))
        tela_cheia = novo_modo
    except pygame.error as erro:
        print("não foi possível alternar a tela:", erro)
        janela = pygame.display.set_mode((LARGURA, ALTURA))
        tela_cheia = False


    # encaixa a imagem sem esticar e deixa preto o espaço que sobrar
def apresentar_tela():
    largura, altura = janela.get_size()

    escala = min(largura / LARGURA, altura / ALTURA)

    # usa uma escala inteira sempre que a resolução permitir
    if escala >= 1:
        escala = int(escala)

    tamanho = (
        max(1, int(LARGURA * escala)),
        max(1, int(ALTURA * escala))
    )

    # mantém os pixels do jogo sem deformações
    imagem = tela

    if tamanho != tela.get_size():
        imagem = pygame.transform.scale(tela, tamanho)

    # centraliza o jogo e preenche o restante com preto
    janela.fill(cores["Preto"])
    janela.blit(
        imagem,
        imagem.get_rect(center=janela.get_rect().center)
    )

    pygame.display.flip()

pygame.display.set_caption("TimeStreaks") #bota o nome na janela do jogo
relogio = pygame.time.Clock() #fps depois
fonte = pygame.font.SysFont("arial", 28, bold = True)
fonte_titulo = pygame.font.SysFont("arial", 80, bold = True)
fonte_inventario = pygame.font.SysFont("arial", 20, bold = True)

# áudio integrado da versão da equipe
if not pygame.mixer.get_init():
    pygame.mixer.init()

def carregar_som(nome, volume):
    som = pygame.mixer.Sound(os.path.join(PASTA, "sounds", nome))
    som.set_volume(volume)
    return som

sound1 = carregar_som("pickupsound.wave", 0.5)
somdano = carregar_som("Damegesound.wave", 0.1)
sommorte = carregar_som("Deathsound.wave", 0.2)
somteletrans = carregar_som("teletransporte.wave", 0.2)
MUSICAS = {"castelo": "castelo_ambiente.wave", "futuro": "bosssom.mp3",
           "labirinto": "labirinto_ambiente.wave", "nexus": "bosssom.mp3"}

def atualizar_musica(estado_anterior, estado_atual):
    if estado_anterior == estado_atual or estado_atual == "segredo":
        return
    pygame.mixer.music.stop()
    if estado_atual in MUSICAS:
        pygame.mixer.music.load(os.path.join(PASTA, "sounds", MUSICAS[estado_atual]))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play()


#labirinto
paredes = []
armadilha = []
for y, linha in enumerate(MAPA): ##### o enumerate vai me devolver qual linha e oq tem nessa linha
    for x, letra in enumerate(linha):##### mesma coisa só que agora pra coluna
        if letra == "#":#se o item da coluna  "letra" for igual a "#" ele entra no iff
            paredes.append(pygame.Rect(x * Tamanho, y* Tamanho, Tamanho, Tamanho)) ### e adiciona em paredes um retangulo no pixel, e o tamanho do retângulo
        elif letra == "P": ######### aqui o "p" serve pra indicar onde o personagem vai começar
            inicio = (x, y) #variável que seta o começo do personagem
        elif letra == "J":
            armadilha.append(pygame.Rect(x * Tamanho, y * Tamanho, Tamanho, Tamanho))

saida = pygame.Rect(SAIDA[0] * Tamanho, SAIDA[1] * Tamanho, Tamanho, Tamanho)
portais = []
for nome, x, y, liberado, destino in PORTAIS:
    area = pygame.Rect(x * Tamanho, y * Tamanho, Tamanho, Tamanho)
    portais.append((nome, area, liberado, destino))

lado = Tamanho - 2 * Margem
personagem = CriarPersonagemLabirinto(os.path.join(PASTA, "imagens", "personagem.png"), lado, lado, 0, 0) #criação do personagem

#pasta com as imagens e animações dos dinossauros
pasta_dinos = os.path.join(PASTA, "imagens", "dinossauros")

inimigos = [
    Inimigo([(13, 9), (5, 9)], Tamanho, lado, 1.0, pasta_dinos),
    Inimigo([(33, 9), (27, 9)], Tamanho, lado, 1.0, pasta_dinos),
    Inimigo([(31, 13), (23, 13)], Tamanho, lado, 1.0, pasta_dinos),
    Inimigo([(9, 7), (9, 1)], Tamanho, lado, 1.0, pasta_dinos),
    Inimigo([(18, 7), (22, 7), (22, 9), (18, 9)], Tamanho, lado, 1.0, pasta_dinos),
]

castelo = Castelo(LARGURA, ALTURA)  # fase 1 (castelo); precisa vir depois do set_mode
hub = Hub(LARGURA, ALTURA, MAPA_HUB, SEGREDOS_HUB, PORTAIS)          # hub com paredes, pilares, portais animados e entradas secretas
futuro = Futuro(LARGURA, ALTURA)    # fase bullet hell
nexus = Nexus(LARGURA, ALTURA, inimigos[0].anim_correndo)
sala = None                         # sala secreta atual (criada ao entrar numa parede rachada)
jogo_concluido = False
volta_segredo = None
volta_hub = INICIO_HUB              # onde o jogador reaparece no hub ao sair de uma sala secreta

coletaveis = {
    "Coletavel_1": Coletavel("Chave", "castelo", 3, 15, Tamanho),
    "Coletavel_2": Coletavel("Botas", "labirinto", 20, 8, Tamanho, os.path.join(PASTA, "imagens", "bota.png")),
    # itens de recompensa: não ficam no mapa (fase "recompensa"), são entregues ao fechar uma fenda
    "Coletavel_3": Coletavel("Concentração", "recompensa", 0, 0, Tamanho),    # castelo: ctrl = andar devagar
    "Coletavel_4": Coletavel("Arma de orbes", "recompensa", 0, 0, Tamanho),   # futuro: f = atirar orbes azuis
}

total_coletaveis = len(coletaveis)
coletaveis_pegos = 0
inventario = []
MensagemAoColetarItemLabirinto = ""
MensagemTempo = 0

# gemas opcionais: 3 em cada área (posições definidas acima)
gemas = [Gema(fase, c, l, Tamanho) for fase, lista in GEMAS_POSICOES.items() for c, l in lista]
total_gemas = len(gemas)
gemas_pegas = 0
salas_secretas = set()   # nomes das salas secretas encontradas (para a tela final)
fendas_fechadas = []     # fases concluídas
tempo_inicio = 0         # milissegundos em que começou o jogo (para a tela final)

# introdução (aparece só na primeira vez que aperta jogar)
INTRO = ["O espaço e o tempo estão se partindo.",
         "Fendas temporais se abriram em três eras distintas, ameaçando apagar tudo o que existe: passado, presente e futuro.",
         "Só você pode viajar pelo tempo. Entre em cada fenda, supere seus perigos e recupere o artefato de cada época.",
         "Só com os três artefatos será possível alcançar o Nexus e selar a linha do tempo para sempre."]
intro_vista = False
intro_i = 0
intro_inicio = 0

# inventário e arma
inventario_aberto = False
olhar = (0, 1)           # última direção em que o jogador andou (é para onde a arma atira)
tiros = []               # orbes azuis em voo
tiro_pronto_em = 0       # ms em que a arma pode atirar de novo (cooldown)
atordoado_ate = {}       # índice do dinossauro -> ms até quando ele fica atordoado
COOLDOWN_TIRO = 500      # ms entre um tiro e outro
VEL_TIRO = 12            # px por quadro (linha reta)
ALCANCE_TIRO = 70        # quadros de vida do tiro (~840 px)

MENSAGENS = {
    "Chave": "Você recebeu uma chave do castelo!",
    "Botas": "Parabéns você pegou um item que te permite correr usando a tecla SHIFT",
    "Concentração": "Você obteve a Concentração! Segure CTRL para andar devagar.",
    "Arma de orbes": "Você obteve a Arma de orbes! Aperte F para atirar orbes azuis.",
}

def coletar(coletavel):
    # tudo o que acontece ao pegar um coletável, em qualquer fase
    global coletaveis_pegos, MensagemAoColetarItemLabirinto, MensagemTempo
    coletavel.coletado = True #some do mapa
    inventario.append(coletavel)
    sound1.play()
    coletaveis_pegos += 1
    MensagemAoColetarItemLabirinto = MENSAGENS.get(coletavel.nome)
    MensagemTempo = pygame.time.get_ticks() + 3000

def coletar_gema(gema):
    global gemas_pegas, MensagemAoColetarItemLabirinto, MensagemTempo
    gema.coletado = True
    sound1.play()
    gemas_pegas += 1
    MensagemAoColetarItemLabirinto = f"Gema coletada! ({gemas_pegas}/{total_gemas})"
    MensagemTempo = pygame.time.get_ticks() + 2000

def fechar_fenda(nome, extra = ""):
    global MensagemAoColetarItemLabirinto, MensagemTempo
    if nome not in fendas_fechadas:
        fendas_fechadas.append(nome)
    faltam = 3 - len(fendas_fechadas)
    if faltam > 0:
        MensagemAoColetarItemLabirinto = f"Fenda temporal fechada! Só mais {faltam} até atingir estabilidade."
    else:
        MensagemAoColetarItemLabirinto = "Fenda temporal fechada! A linha do tempo está quase estável..."
    if extra:  # item ganho ao fechar a fenda
        MensagemAoColetarItemLabirinto += " " + extra
    MensagemTempo = pygame.time.get_ticks() + (7000 if extra else 4000)

def liberar(destino):
    # destrava o portal do hub que leva para "destino"
    global portais
    portais = [(n, a, True if d == destino else l, d) for n, a, l, d in portais]

# o nexus fica escondido até as três fendas serem fechadas
def portais_visiveis():
    return [(n, a, (gemas_pegas == total_gemas) if d == "nexus" else l, d)
            for n, a, l, d in portais if d != "nexus" or len(fendas_fechadas) == 3]

def resumo_gemas():
    return {f: (sum(g.coletado for g in gemas if g.fase == f), sum(1 for g in gemas if g.fase == f))
            for f in ("castelo", "labirinto", "futuro")}

def gema_visivel(g):
    # a gema do quarto do rei só aparece depois que a porta do quarto abre
    if g.fase == "castelo":
        c0, c1, l0, l1 = SALA_QUARTO
        if c0 <= g.coluna <= c1 and l0 <= g.linha <= l1:
            return castelo.quarto_aberto
    return True

def posicionar(casa):
    personagem.rect.topleft = (casa[0] * Tamanho + Margem, casa[1] * Tamanho + Margem)

def reiniciar_labirinto():
    # vida cheia, jogador no começo e dinossauros de volta a patrulha
    posicionar(inicio)
    personagem.restaurar_vida()
    atordoado_ate.clear()
    for inimigo in inimigos:
        inimigo.reiniciar()

def mover(rect, dx, dy, obstaculos, limite = None): #####função para mover (limite: área onde o retângulo pode ficar)
    rect.x += dx   ####quando o retângulo andar o x vai ser = a dx
    for p in obstaculos: #####laço para rodar tudo que tiver na lista paredes
        if rect.colliderect(p): ###serve pra ver se dois retângulos estão colidindo
            if dx > 0: ## se dx for maior que zero ou seja, estiver andando pra direita
                rect.right = p.left ##### quando colidir, a gente seta a direita do retângulo como a esquerda da parede
            if dx < 0: ## se dx for menor que zero, significa que ta andando pra esquerda
                rect.left = p.right # dai a esquerda do retangulo vira a esquerda da parede

    rect.y += dy ###################### a mesma coisa que rect.x só que serve pro eixo y
    for p in obstaculos:
        if rect.colliderect(p):
            if dy > 0:
                rect.bottom = p.top
            if dy < 0:
                rect.top = p.bottom

    rect.clamp_ip(limite if limite else tela.get_rect())  # não deixa sair da tela (ou do mundo, no castelo)

def escrever(texto, fonte_usada, cor, centro):
    imagem = fonte_usada.render(texto, True, cor)
    tela.blit(imagem, imagem.get_rect(center = centro))

def hud():
    # contadores no canto da tela
    escrever(f"Coletáveis: {coletaveis_pegos}/{total_coletaveis}", fonte_inventario, cores["Branco"], (150, 25))
    escrever(f"Gemas: {gemas_pegas}/{total_gemas}", fonte_inventario, cores["Branco"], (150, 50))
    escrever("[I] Inventário", fonte_inventario, cores["Cinza Claro"], (150, 75))
    if coletaveis["Coletavel_4"].coletado:  # barra de recarga da arma
        pronto = 1 - min(1, max(0, tiro_pronto_em - pygame.time.get_ticks()) / COOLDOWN_TIRO)
        pygame.draw.rect(tela, cores["Cinza"], (50, 92, 200, 8))
        pygame.draw.rect(tela, cores["Azul Orbe"], (50, 92, int(200 * pronto), 8))

def barra_de_vida():
    fundo = pygame.Rect(LARGURA - 200 - 20, 11, 200, 18)
    cheia = fundo.copy()
    cheia.width = fundo.width * personagem.vida_atual // personagem.vida_maxima
    pygame.draw.rect(tela, cores["Preto"], fundo)
    pygame.draw.rect(tela, cores["Vermelho"], cheia)
    pygame.draw.rect(tela, cores["Branco"], fundo, 2)

# ---------- arma de orbes ----------
def limite_do_mundo():
    if estado == "castelo":
        return castelo.mundo
    if estado == "futuro":
        return futuro.mundo
    if estado == "nexus":
        return nexus.mundo
    if estado == "segredo":
        return sala.janela
    return tela.get_rect()

def obstaculos_do_tiro(r):
    if estado == "labirinto":
        return paredes
    if estado == "hub":
        return hub.paredes
    if estado == "castelo":
        return castelo.obstaculos(r)
    if estado == "segredo":
        return getattr(sala, "obstaculos", [sala.npc])
    return []

def camera_atual():
    if estado == "castelo":
        return castelo.camera(personagem)
    if estado == "futuro":
        return futuro.camera(personagem)
    if estado == "segredo" and isinstance(sala, SalaPosJogo):
        return sala.camera(personagem)
    return 0, 0

def atirar():
    # tecla f: orbe azul em linha reta, na direção em que o jogador está olhando (com cooldown)
    global tiro_pronto_em
    agora = pygame.time.get_ticks()
    if agora < tiro_pronto_em:
        return
    tiro_pronto_em = agora + COOLDOWN_TIRO
    n = math.hypot(olhar[0], olhar[1]) or 1
    cx, cy = personagem.rect.center
    tiros.append({"x": float(cx), "y": float(cy), "vx": olhar[0] / n * VEL_TIRO, "vy": olhar[1] / n * VEL_TIRO,
                  "estado": estado, "vida": ALCANCE_TIRO})

def atualizar_tiros():
    tiros[:] = [t for t in tiros if t["estado"] == estado]   # tiro de outra fase some
    limite = limite_do_mundo()
    agora = pygame.time.get_ticks()
    for t in tiros[:]:
        t["x"] += t["vx"]
        t["y"] += t["vy"]
        t["vida"] -= 1
        r = pygame.Rect(0, 0, 12, 12)
        r.center = (int(t["x"]), int(t["y"]))
        gasto = t["vida"] <= 0 or not limite.collidepoint(r.center)          # acabou o alcance ou saiu do mundo
        if not gasto:
            gasto = any(r.colliderect(o) for o in obstaculos_do_tiro(r))      # bateu numa parede
        if not gasto and estado == "labirinto":
            for i, dino in enumerate(inimigos):                              # atordoa o dinossauro
                if r.colliderect(dino.rect):
                    atordoado_ate[i] = agora + 2500
                    gasto = True
                    break
        if not gasto and estado == "futuro":
            for b in futuro.balas:                                           # derruba uma bala do boss
                if (b[0] - t["x"]) ** 2 + (b[1] - t["y"]) ** 2 < 22 ** 2:
                    futuro.balas.remove(b)
                    gasto = True
                    break
        if not gasto and estado == "nexus":
            gasto = nexus.acertar(r)
        if gasto:
            tiros.remove(t)

def desenhar_tiros(cx, cy):
    for t in tiros:
        p = (int(t["x"] - cx), int(t["y"] - cy))
        pygame.draw.circle(tela, cores["Azul Orbe"], p, 8)
        pygame.draw.circle(tela, cores["Brilho Orbe"], p, 8, 2)

# ---------- inventário ----------
ITENS_INVENTARIO = [  # (nome, chave em coletaveis, descrição)
    ("Chave", "Coletavel_1", "Três chaves abrem a saída pelo trono."),
    ("Botas", "Coletavel_2", "Segure SHIFT para correr."),
    ("Concentração", "Coletavel_3", "Segure CTRL para andar devagar."),
    ("Arma de orbes", "Coletavel_4", "Aperte F para atirar orbes em linha reta."),
]
ICONES = {}

def desenhar_icone(nome, centro):
    cx, cy = centro
    item = next(c for c in coletaveis.values() if c.nome == nome)
    if item.imagem:   # se o item tem imagem (ex.: botas), usa ela
        if nome not in ICONES:
            ICONES[nome] = pygame.transform.scale(item.imagem, (64, 64))
        tela.blit(ICONES[nome], ICONES[nome].get_rect(center = centro))
    elif nome == "Chave":
        pygame.draw.circle(tela, cores["Dourado"], (cx - 14, cy), 14, 5)
        pygame.draw.line(tela, cores["Dourado"], (cx, cy), (cx + 26, cy), 5)
        pygame.draw.line(tela, cores["Dourado"], (cx + 20, cy), (cx + 20, cy + 10), 4)
    elif nome == "Concentração":
        for raio in (8, 18, 28):
            pygame.draw.circle(tela, cores["Ciano Cristal"], centro, raio, 3)
    else:   # arma de orbes
        pygame.draw.circle(tela, cores["Azul Orbe"], centro, 16)
        pygame.draw.circle(tela, cores["Brilho Orbe"], centro, 16, 3)
        for i in range(1, 4):
            pygame.draw.circle(tela, cores["Azul Rastro"], (cx - 18 - i * 11, cy), 9 - 2 * i)

def desenhar_inventario():
    sombra = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    sombra.fill(cores["Sombra Inventário"])
    tela.blit(sombra, (0, 0))
    caixa = pygame.Rect(0, 0, 900, 470)
    caixa.center = (LARGURA // 2, ALTURA // 2)
    pygame.draw.rect(tela, cores["Fundo Painel"], caixa, border_radius = 12)
    pygame.draw.rect(tela, cores["Borda Dourada"], caixa, 3, border_radius = 12)
    escrever("Inventário", fonte, cores["Dourado"], (caixa.centerx, caixa.y + 32))
    for i, (nome, chave, descricao) in enumerate(ITENS_INVENTARIO):
        slot = pygame.Rect(caixa.x + 20 + i * 220, caixa.y + 65, 200, 215)
        tem = coletaveis[chave].coletado
        pygame.draw.rect(tela, cores["Slot Ativo"] if tem else cores["Slot Inativo"], slot, border_radius = 8)
        pygame.draw.rect(tela, cores["Amarelo"] if tem else cores["Borda Slot"], slot, 2, border_radius = 8)
        if tem or nome == "Chave":
            desenhar_icone(nome, (slot.centerx, slot.y + 55))
            escrever(f"Chaves: {len(castelo.chaves)}/3" if nome == "Chave" else nome, fonte_inventario, cores["Amarelo"], (slot.centerx, slot.y + 115))
            for n, linha in enumerate(quebrar_texto(descricao, fonte_inventario, slot.w - 20)[:4]):
                escrever(linha, fonte_inventario, cores["Branco"], (slot.centerx, slot.y + 145 + n * 22))
        else:
            escrever("?", fonte_titulo, cores["Ícone Inativo"], (slot.centerx, slot.y + 70))
            escrever("Ainda não obtido", fonte_inventario, cores["Texto Inativo"], (slot.centerx, slot.y + 150))
    seg = (pygame.time.get_ticks() - tempo_inicio) // 1000
    linhas = [f"Gemas: {gemas_pegas}/{total_gemas}",
              f"Salas secretas: {len(salas_secretas)}/5",
              f"Fendas fechadas: {len(fendas_fechadas)}/3",
              f"Tempo de jogo: {seg // 60:02d}:{seg % 60:02d}"]
    for n, texto in enumerate(linhas):
        escrever(texto, fonte_inventario, cores["Ciano Menu"], (caixa.centerx, caixa.y + 305 + n * 28))
    escrever("[I], [TAB] ou [ESC] para fechar", fonte_inventario, cores["Cinza"], (caixa.centerx, caixa.bottom - 22))

def carregar(nome):
    img = pygame.image.load(os.path.join(PASTA, "imagens", "labirinto", nome)).convert_alpha()
    return pygame.transform.scale(img, (Tamanho, Tamanho))

img_parede = carregar("parede_pre.png")
img_chaos = [carregar("chao_pre1.png"), carregar("chao_pre2.png"), carregar("chao_pre3.png")]
img_espinhos = carregar("espinhos_pre.png")
img_porta = carregar("caverna_pre.png")
img_tocha = carregar("cipo_pre.png")

capa = pygame.image.load(os.path.join(PASTA, "imagens", "capa.png")).convert()
capa = pygame.transform.scale(capa, (LARGURA, ALTURA))  # estica para o tamanho da janela
BOTOES = [pygame.Rect(LARGURA // 2 - 110, 270 - 28 + i * 70, 220, 56) for i in range(2)]  # jogar e sair dentro do portal
#principal
OPCOES = ["Jogar", "Sair"]
# entradas que só aparecem depois da vitória no nexus
entrada_castelo = pygame.Rect(44 * Tamanho, 23 * Tamanho, Tamanho, Tamanho)
entrada_futuro = pygame.Rect(120, 0, 100, 65)
entrada_labirinto = pygame.Rect(Tamanho, 13 * Tamanho, Tamanho, Tamanho)


def abrir_segredo_final(tipo):
    global sala, estado, volta_segredo
    volta_segredo = (estado, personagem.rect.topleft)
    salas_secretas.add(tipo)
    tiros.clear()
    pygame.mixer.music.stop()
    sala = SalaPosJogo(LARGURA, ALTURA, tipo)
    sala.entrar(personagem)
    estado = "segredo"


def sair_segredo():
    global estado, volta_segredo
    sala.parar()
    tiros.clear()
    if volta_segredo:
        estado, personagem.rect.topleft = volta_segredo
        volta_segredo = None
        # afasta o jogador do portal para não entrar de novo no mesmo quadro
        if estado == "labirinto":
            posicionar((1, 12))
        elif estado == "futuro":
            personagem.rect.center = (170, 110)
    else:
        estado = "hub"
        posicionar(volta_hub)


opcao = 0
estado = "menu"  # "menu", "hub", "labirinto", "castelo", "futuro" ou "segredo"
FINAL = ["As formas se dissolvem em luz...", "A linha do tempo está estável. Todas as eras estão a salvo."]
CREDITOS = [
    "Leandro Henrique Peixoto da Silva Borba <lhpsb>",
    "Gabriel Henrique Pereira Da Silva <Ghps3>",
    "Davi Rafael Moura da Silva <drms>",
    "Isaque Gabriel Espindola Rocha <iger>",
    "Erick Unkelbach <eus>",
]
rodando = True

while rodando:
    estado_anterior = estado

    # 1 eventos
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False #acaba o loop principal
        elif evento.type == pygame.KEYDOWN:
            # funciona também durante diálogos, inventário e minigames
            if evento.key == pygame.K_F11 or (evento.key == pygame.K_RETURN and evento.mod & pygame.KMOD_ALT):
                alternar_tela_cheia()
                continue
            if inventario_aberto:  # com o inventário aberto o jogo fica pausado e só as teclas de fechar funcionam
                if evento.key in (pygame.K_i, pygame.K_TAB, pygame.K_ESCAPE):
                    inventario_aberto = False
                continue
            if evento.key in (pygame.K_i, pygame.K_TAB) and estado not in ("menu", "intro", "final", "creditos"):
                inventario_aberto = True
                continue
            if estado == "menu":
                if evento.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    opcao = 1 - opcao
                elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if OPCOES[opcao] == "Jogar":
                        if intro_vista:
                            estado = "hub"
                            posicionar(INICIO_HUB)
                        else:
                            estado = "intro"
                            intro_i = 0
                            intro_inicio = pygame.time.get_ticks()
                    else:
                        rodando = False #acaba o loop principal
            elif estado == "intro" and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
                terminou = evento.key == pygame.K_ESCAPE   # esc pula a introdução
                if not terminou:
                    if (pygame.time.get_ticks() - intro_inicio) * 0.045 < len(INTRO[intro_i]):
                        intro_inicio = -100000   # mostra a página inteira de uma vez
                    else:
                        intro_i += 1
                        intro_inicio = pygame.time.get_ticks()
                        terminou = intro_i >= len(INTRO)
                if terminou:
                    intro_vista = True
                    estado = "hub"
                    posicionar(INICIO_HUB)
                    tempo_inicio = pygame.time.get_ticks()

            # depois da vitória, mostra as mensagens finais antes dos créditos
            elif estado == "final":
                if evento.key in (pygame.K_RETURN, pygame.K_e, pygame.K_SPACE):
                    final_i += 1
                    if final_i >= len(FINAL):
                        estado = "creditos"

            # volta ao hub sem perder o que foi conquistado
            elif estado == "creditos":
                if evento.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    estado = "hub"
                    posicionar(INICIO_HUB)
                    tiros.clear()
                    personagem.restaurar_vida()
            elif estado == "castelo" and castelo.desafio:
                castelo.tecla_desafio(evento.key)
            elif estado == "nexus" and (nexus.memoria or nexus.vida <= 0) and evento.key != pygame.K_ESCAPE:
                vida_antes = nexus.vida
                nexus.tecla(evento.key, personagem)
                if vida_antes <= 0 and nexus.vida > 0:
                    tiros.clear()
            elif estado == "castelo" and evento.key in (pygame.K_e, pygame.K_RETURN):
                if jogo_concluido and not castelo.dialogo and personagem.rect.inflate(30, 30).colliderect(entrada_castelo):
                    abrir_segredo_final("uma")
                else:
                    castelo.interagir(personagem)
            elif estado == "segredo" and evento.key in (pygame.K_e, pygame.K_RETURN):
                sala.interagir(personagem)     # falar com o moxxie / relógio
            elif estado == "futuro" and evento.key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN):
                futuro.lancar()                # lançar o orbe de volta no boss (ou tentar de novo)
            elif evento.key == pygame.K_f and coletaveis["Coletavel_4"].coletado and estado in ("hub", "labirinto", "castelo", "futuro", "segredo", "nexus"):
                atirar()                       # arma de orbes (ganha ao fechar a fenda do futuro)
            elif evento.key == pygame.K_ESCAPE:
                if estado in ("labirinto", "castelo", "futuro", "segredo", "nexus"):
                    if estado == "segredo":
                        sair_segredo()
                        continue
                    else:
                        if estado == "labirinto":
                            personagem.restaurar_vida()
                        posicionar(INICIO_HUB)
                    estado = "hub"
                else:
                    estado = "menu"

    # 2 movimento (setas ou wasd)
    if estado not in ("menu", "intro", "final", "creditos") and not inventario_aberto:
        teclas = pygame.key.get_pressed() #####esse comando serve pra ver qual tecla esta sendo pressionada
        dx = ((teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])) * Velocidade ## direção que ele vai andar vai * pela velocidade (direção - outra direção pra caso ele apertar as duas, se anularem)
        dy = ((teclas[pygame.K_DOWN] or teclas[pygame.K_s]) - (teclas[pygame.K_UP] or teclas[pygame.K_w])) * Velocidade ## mesma coisa só que de cima pra baixo

        TaPodendoCorrer = coletaveis["Coletavel_2"].coletado

        if TaPodendoCorrer:

            if teclas[pygame.K_LSHIFT] and teclas[pygame.K_RIGHT] or teclas[pygame.K_LSHIFT] and teclas[pygame.K_d]:
                dx = ((teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])) * Velocidade * 2
            if teclas[pygame.K_LSHIFT] and teclas[pygame.K_LEFT] or teclas[pygame.K_LSHIFT] and teclas[pygame.K_a]:
                dx = ((teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])) * Velocidade * 2
            if teclas[pygame.K_LSHIFT] and teclas[pygame.K_DOWN] or teclas[pygame.K_LSHIFT] and teclas[pygame.K_s]:
                dy = ((teclas[pygame.K_DOWN] or teclas[pygame.K_s]) - (teclas[pygame.K_UP] or teclas[pygame.K_w])) * Velocidade * 2
            if teclas[pygame.K_LSHIFT] and teclas[pygame.K_UP] or teclas[pygame.K_LSHIFT] and teclas[pygame.K_w]:
                dy = ((teclas[pygame.K_DOWN] or teclas[pygame.K_s] ) - (teclas[pygame.K_UP] or teclas[pygame.K_w])) * Velocidade * 2

        # direção em que o jogador está olhando (a arma atira nessa direção)
        ix = int(bool(teclas[pygame.K_RIGHT] or teclas[pygame.K_d])) - int(bool(teclas[pygame.K_LEFT] or teclas[pygame.K_a]))
        iy = int(bool(teclas[pygame.K_DOWN] or teclas[pygame.K_s])) - int(bool(teclas[pygame.K_UP] or teclas[pygame.K_w]))
        if ix or iy:
            olhar = (ix, iy)

        # item concentração: segurar ctrl = andar devagar (vale mais que o shift)
        if coletaveis["Coletavel_3"].coletado and (teclas[pygame.K_LCTRL] or teclas[pygame.K_RCTRL]):
            dx = ((dx > 0) - (dx < 0)) * 2
            dy = ((dy > 0) - (dy < 0)) * 2

        if estado == "hub":
            bloqueados = [area for nome, area, liberado, destino in portais_visiveis() if not liberado]
            mover(personagem.rect, dx, dy, bloqueados + hub.paredes)  # portais travados + paredes e pilares do hub
            for nome, area, liberado, destino in portais_visiveis():
                if liberado and area.collidepoint(personagem.rect.center):
                    estado = destino
                    if estado == "castelo":
                        castelo.entrar(personagem)
                        if jogo_concluido:
                            # deixa livre o corredor em frente à porta da sala secreta
                            castelo.guardas["Guarda da cozinha"].colocar(42, 22)
                    elif estado == "futuro":
                        futuro.entrar(personagem)
                        if jogo_concluido:
                            futuro.balas.clear()
                            futuro.orbes.clear()
                            futuro.tiros.clear()

                    # a fase final usa a arma e o movimento que o jogador já conhece
                    elif estado == "nexus":
                        nexus.entrar(personagem)
                    else:
                        reiniciar_labirinto()
                    break
            segredo = hub.segredo_em(personagem.rect) if estado == "hub" else None
            if segredo:  # entrou numa parede rachada
                tipo, volta_hub = segredo
                salas_secretas.add(tipo)
                pygame.mixer.music.stop()
                sala = SalaSecreta(LARGURA, ALTURA, tipo)
                sala.entrar(personagem)
                estado = "segredo"
        elif estado == "castelo":
            # compara a quantidade de chaves para tocar o som quando uma nova é obtida
            chaves_antes = len(castelo.chaves)
            castelo.atualizar(personagem, mover, dx, dy)
            if len(castelo.chaves) > chaves_antes and coletaveis["Coletavel_1"].coletado:
                sound1.play()
            if castelo.chaves and not coletaveis["Coletavel_1"].coletado:
                coletar(coletaveis["Coletavel_1"])  # a chave conta como coletável 1
            if castelo.concluido:  # saiu pela porta: volta ao hub e libera a fase 2
                castelo.concluido = False
                estado = "hub"
                posicionar(INICIO_HUB)
                liberar("labirinto")
                novo = not coletaveis["Coletavel_3"].coletado
                if novo:
                    coletar(coletaveis["Coletavel_3"])  # recompensa: concentração
                fechar_fenda("castelo", MENSAGENS["Concentração"] if novo else "")
        elif estado == "labirinto":
            mover(personagem.rect, dx, dy, paredes) #chama a função de move

            vida_anterior = personagem.vida_atual
            agora = pygame.time.get_ticks()
            for i, inimigo in enumerate(inimigos):
                if agora >= atordoado_ate.get(i, 0):  # atordoado pela arma: não anda e não machuca
                    inimigo.atualizar(personagem, paredes, MAPA, armadilha)

            if personagem.vida_atual <= 0:
                sommorte.play()
                reiniciar_labirinto()
                MensagemAoColetarItemLabirinto = "Os dinossauros te pegaram! Tente de novo."
                MensagemTempo = pygame.time.get_ticks() + 3000

            elif personagem.vida_atual < vida_anterior:
                somdano.play()

            for coletavel in coletaveis.values():
                if coletavel.fase == estado:#vai ver se o coletavel é da fase que ele está
                    if not coletavel.coletado:# verifica se não foi coletado
                        if personagem.rect.colliderect(coletavel.rect):
                            coletar(coletavel)

            for a in armadilha:
                if a.collidepoint(personagem.rect.center):
                    somteletrans.play()
                    posicionar(inicio)
                    for inimigo in inimigos:
                        inimigo.reiniciar()  # senão o dinossauro te seguiria até o começo

            if jogo_concluido and entrada_labirinto.collidepoint(personagem.rect.center):
                abrir_segredo_final("bug")
            elif saida.collidepoint(personagem.rect.center):
                estado = "hub"
                personagem.restaurar_vida()
                posicionar(INICIO_HUB)
                liberar("futuro")
                fechar_fenda("labirinto")
        elif estado == "futuro":
            vida_futuro_anterior = futuro.vida
            if jogo_concluido:
                mover(personagem.rect, dx, dy, [], futuro.mundo)
                if entrada_futuro.collidepoint(personagem.rect.center):
                    abrir_segredo_final("oldman")
            else:
                futuro.atualizar(personagem, mover, dx, dy)
            if futuro.vida < vida_futuro_anterior:
                (sommorte if futuro.vida <= 0 else somdano).play()
            if estado == "futuro" and futuro.concluido:  # derrotou o boss: volta ao hub
                futuro.concluido = False
                estado = "hub"
                posicionar(INICIO_HUB)
                novo = not coletaveis["Coletavel_4"].coletado
                if novo:
                    coletar(coletaveis["Coletavel_4"])  # recompensa: arma de orbes
                fechar_fenda("futuro", MENSAGENS["Arma de orbes"] if novo else "")
        elif estado == "nexus":
            vida_antes = nexus.vida
            nexus.atualizar(personagem, mover, dx, dy)
            if nexus.vida < vida_antes:
                (sommorte if nexus.vida <= 0 else somdano).play()

            # guarda o tempo total da partida antes de mostrar o final
            if nexus.concluido:
                jogo_concluido = True
                estado = "final"
                final_i = 0
                tempo_final = (pygame.time.get_ticks() - tempo_inicio)//1000
        elif estado == "segredo":
            sala.atualizar(personagem, mover, dx, dy)
            if sala.saiu:
                sair_segredo()

        if estado not in ("final", "creditos") and not (estado == "nexus" and nexus.memoria):
            atualizar_tiros()

        # gemas: vale para qualquer fase (as posições estão no mundo, então a colisão é igual com ou sem câmera)
        if estado in ("castelo", "labirinto", "futuro"):
            for g in gemas:
                if g.fase == estado and not g.coletado and gema_visivel(g) and personagem.rect.colliderect(g.rect):
                    coletar_gema(g)

    atualizar_musica(estado_anterior, estado)

    # 3 desenhos das areas
    tela.fill(cores["Preto"])###pinta o "fundo" da tela de preto
    t = pygame.time.get_ticks() / 1000   # segundos (animações do hub e das gemas)

    if estado == "menu":
        tela.blit(capa, (0, 0))  # capa no fundo (o título "timestreaks" já está desenhado nela)
        for i, texto in enumerate(OPCOES):
            ativo = (i == opcao)
            cor = cores["Amarelo"] if ativo else cores["Ciano Menu"]  # amarelo no selecionado, ciano claro no outro
            fundo = pygame.Surface(BOTOES[i].size, pygame.SRCALPHA)  # fundo escuro semitransparente para o texto ler bem sobre o portal
            pygame.draw.rect(fundo, cores["Fundo Menu Translúcido"], fundo.get_rect(), border_radius = 28)
            tela.blit(fundo, BOTOES[i].topleft)
            pygame.draw.rect(tela, cor, BOTOES[i], 3, border_radius = 28)  # moldura arredondada
            escrever(texto, fonte, cor if ativo else cores["Branco"], BOTOES[i].center)  # texto centralizado no botão
    elif estado == "intro":
        restante = int((pygame.time.get_ticks() - intro_inicio) * 0.045)   # efeito de máquina de escrever (45 letras/s)
        for n, linha in enumerate(quebrar_texto(INTRO[intro_i], fonte, LARGURA - 300)):
            trecho = linha[:max(0, restante)]
            if trecho:
                tela.blit(fonte.render(trecho, True, cores["Branco"]), (150, 200 + n * 42))
            restante -= len(linha) + 1
        escrever("[Enter] continuar     [ESC] pular", fonte_inventario, cores["Cinza"], (LARGURA // 2, ALTURA - 40))
    elif estado == "final":
        escrever(FINAL[final_i], fonte, cores["Branco"], (LARGURA//2, ALTURA//2))
        escrever("[Enter] continuar", fonte_inventario, cores["Cinza"], (LARGURA//2, ALTURA-40))
    elif estado == "creditos":
        escrever("PARABÉNS!", fonte_titulo, cores["Dourado"], (LARGURA//2, 90))
        for i, linha in enumerate(["Você restaurou a linha do tempo. Obrigado por jogar!", f"Cristais: {gemas_pegas}/9", f"Salas secretas: {len(salas_secretas)}/5", f"Tempo: {tempo_final//60:02d}:{tempo_final%60:02d}", *CREDITOS, "[Enter] continuar explorando"]):
            escrever(linha, fonte_inventario, cores["Branco"], (LARGURA//2, 150+i*36))
    else:
        if estado == "hub":
            hub.desenhar(tela, portais_visiveis(), {**resumo_gemas(), "nexus": (gemas_pegas, total_gemas)}, t)
            hud()

        elif estado == "labirinto":
            rnd = random.Random(42)

            for y, linha in enumerate(MAPA):
                for x, letra in enumerate(linha):

                    posica = (x * Tamanho, y * Tamanho) # posição em pixels dessa casa

                    if letra == "#":
                        tela.blit(img_parede, posica) # desenha uma das 3 imagens de parede (pedregulho)

                        livre_embaixo = y + 1 < len(MAPA) and x < len(MAPA[y + 1]) and MAPA[y + 1][x] != "#" # vê se tem chão embaixo dessa parede

                        if livre_embaixo and rnd.random() < 0.10: ### 10% de chance de ter tocha
                            tela.blit(img_tocha, posica)

                    elif letra == "J":
                        tela.blit(img_chaos[0], posica)   # chão normal por baixo
                        tela.blit(img_espinhos, posica)   # espinhos (transparentes) por cima
                    else:
                        tela.blit(rnd.choice(img_chaos), posica) # chão medieval no lugar do preto

            tela.blit(img_porta, saida.topleft) ### porta de madeira na saída

            for coletavel in coletaveis.values():# desenha o coletavel só da fase do labirinto por enquanto, só como teste mesmo
                if coletavel.fase == estado:
                    coletavel.DesenharNaTela(tela, cores["Amarelo"])
            for g in gemas:
                if g.fase == "labirinto":
                    g.desenhar_camera(tela, 0, 0, t)

            for i, inimigo in enumerate(inimigos):
                inimigo.DesenharNaTela(tela)
                if pygame.time.get_ticks() < atordoado_ate.get(i, 0):   # anel azul = atordoado
                    pygame.draw.circle(tela, cores["Azul Atordoamento"], inimigo.rect.center, 24, 3)

            hud()
            barra_de_vida()
            if jogo_concluido:
                desenhar_entrada(tela, entrada_labirinto, "vortex")

        elif estado == "castelo":
            castelo.desenhar(tela, personagem)  # o castelo desenha o jogador com a câmera
            if jogo_concluido:
                desenhar_entrada(tela, entrada_castelo.move(*[-v for v in castelo.camera(personagem)]), "porta")
            cam_x, cam_y = castelo.camera(personagem)
            for g in gemas:
                if g.fase == "castelo" and gema_visivel(g):
                    g.desenhar_camera(tela, cam_x, cam_y, t)
            hud() # coletáveis e gemas no castelo
        elif estado == "futuro":
            futuro.desenhar(tela, personagem, [g for g in gemas if g.fase == "futuro"])  # desenha o jogador com a câmera
            if jogo_concluido:
                desenhar_entrada(tela, entrada_futuro.move(*[-v for v in futuro.camera(personagem)]), "falha")
            hud()
        elif estado == "nexus":
            nexus.desenhar(tela, personagem)
            hud()
        elif estado == "segredo":
            sala.desenhar(tela, personagem)
        if estado not in ("castelo", "futuro", "segredo", "nexus"):
            personagem.DesenharNaTela(tela) #desenhar o personagem na tela usando o método desenharnatela da função criarpersonagemdolabirinto
        if estado == "labirinto":
            for inimigo in inimigos:
                inimigo.DesenharEfeito(tela)  # estrela da mordida
    if estado not in ("menu", "intro", "final", "creditos"):
        cam_x, cam_y = camera_atual()
        if not (estado == "nexus" and nexus.memoria) and not (estado == "castelo" and castelo.desafio):
            desenhar_tiros(cam_x, cam_y)      # orbes azuis em voo
        if inventario_aberto:
            desenhar_inventario()
    if pygame.time.get_ticks() < MensagemTempo:
        altura_mensagem = ALTURA - 85 if estado == "futuro" else ALTURA - 40
        escrever(MensagemAoColetarItemLabirinto, fonte_inventario, cores["Amarelo"], (LARGURA // 2, altura_mensagem))
    apresentar_tela()
    relogio.tick(Fps) #seta o fps do game
pygame.quit() #### quando acabar o while, ele fecha o pygame
