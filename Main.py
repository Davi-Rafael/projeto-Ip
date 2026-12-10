import pygame
from Constantes import cores, Tamanho, Fps, Velocidade, Margem, MAPA, SAIDA, INICIO_HUB
from extras import PORTAIS, GEMAS_POSICOES   # PORTAIS agora vem do extras.py (inclui o portal do Futuro)
from Classes import CriarPersonagemLabirinto, Coletavel, Inimigo
from castelo import Castelo, SALA_QUARTO
from gemas import Gema
from hub import Hub
from futuro import Futuro
from segredos import SalaSecreta
import os
import random

PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde o main.py está

pygame.init()
LARGURA, ALTURA = len(MAPA[0]) * Tamanho, len(MAPA) * Tamanho  # tela do tamanho do mapa
tela = pygame.display.set_mode((LARGURA, ALTURA)) #
pygame.display.set_caption("TimeStreaks") #Bota o nome na janela do jogo
relogio = pygame.time.Clock() #fps depois
fonte = pygame.font.SysFont("arial", 28, bold=True)
fonte_titulo = pygame.font.SysFont("arial", 80, bold=True)
fonte_inventario = pygame.font.SysFont("arial", 20, bold=True)

sound1 = pygame.mixer.Sound('sounds/pickupsound.wave')
sound1.set_volume(0.2)
somdano = pygame.mixer.Sound('sounds/Damegesound.wave')
somdano.set_volume(0.1)
sommorte = pygame.mixer.Sound('sounds/Deathsound.wave')
sommorte.set_volume(0.2)
somteletrans = pygame.mixer.Sound('sounds/teletransporte.wave')
somteletrans.set_volume(0.2)
somboss = pygame.mixer.music.load('sounds/bosssom.mp3')




#labirinto
paredes = [] 
armadilha = []
for y, linha in enumerate(MAPA): ##### o enumerate vai me devolver qual linha e oq tem nessa linha
    for x, letra in enumerate(linha):##### mesma coisa só que agora pra coluna
        if letra == "#":#se o item da coluna  "letra" for igual a "#" ele entra no iff
            paredes.append(pygame.Rect(x * Tamanho, y* Tamanho, Tamanho, Tamanho)) ### e adiciona em paredes um retangulo no pixel, e o tamanho do retângulo
        elif letra == "P": ######### aqui o "P" serve pra indicar onde o personagem vai começar
            inicio = (x,y) #variável que seta o começo do personagem
        elif letra == "J": 
            armadilha.append(pygame.Rect(x * Tamanho, y * Tamanho, Tamanho, Tamanho))

saida = pygame.Rect(SAIDA[0] * Tamanho, SAIDA[1] * Tamanho, Tamanho, Tamanho)
portais = []
for nome, x, y, liberado, destino in PORTAIS:
    area = pygame.Rect(x * Tamanho, y * Tamanho, Tamanho, Tamanho)
    portais.append((nome, area, liberado, destino))

lado = Tamanho - 2 * Margem
personagem = CriarPersonagemLabirinto(os.path.join(PASTA, "imagens", "personagem.png"), lado, lado, 0, 0) #CRIAÇÃO DO PERSONAGEM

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
hub = Hub(LARGURA, ALTURA)          # hub com paredes, pilares, portais animados e entradas secretas
futuro = Futuro(LARGURA, ALTURA)    # fase bullet hell
vida_futuro_anterior = futuro.vida
sala = None                         # sala secreta atual (criada ao entrar numa parede rachada)
volta_hub = INICIO_HUB              # onde o jogador reaparece no hub ao sair de uma sala secreta

coletaveis = {
    "Coletavel_1": Coletavel("Chave", "castelo", 3, 15, Tamanho),
    "Coletavel_2": Coletavel("Botas", "labirinto", 20, 8, Tamanho, os.path.join(PASTA, "imagens", "bota.png")),
    "Coletavel_3": Coletavel("depois define 3", "outra fase", 7, 7, Tamanho)#Ainda temos que definir quais são e onde vão ficar
}

total_coletaveis = len(coletaveis)
coletaveis_pegos = 0
inventario = []
MensagemAoColetarItemLabirinto = ""
MensagemTempo = 0

# gemas opcionais: 3 em cada área (posições em extras.py)
gemas = [Gema(fase, c, l, Tamanho) for fase, lista in GEMAS_POSICOES.items() for c, l in lista]
total_gemas = len(gemas)
gemas_pegas = 0
salas_secretas = set()   # nomes das salas secretas encontradas (para a tela final)
fendas_fechadas = []     # fases concluídas
tempo_inicio = 0         # milissegundos em que apertou "Jogar" (para a tela final)

MENSAGENS = {
    "Chave": "Você pegou a chave do castelo!",
    "Botas": "Parabéns você pegou um item que te permite correr usando a tecla SHIFT",
}

def coletar(coletavel):
    # tudo o que acontece ao pegar um coletável, em qualquer fase
    global coletaveis_pegos, MensagemAoColetarItemLabirinto, MensagemTempo
    coletavel.coletado = True #some do mapa
    inventario.append(coletavel)
    coletaveis_pegos += 1
    MensagemAoColetarItemLabirinto = MENSAGENS.get(coletavel.nome)
    MensagemTempo = pygame.time.get_ticks() + 3000

def coletar_gema(gema):
    global gemas_pegas, MensagemAoColetarItemLabirinto, MensagemTempo
    gema.coletado = True
    gemas_pegas += 1
    MensagemAoColetarItemLabirinto = f"Gema coletada! ({gemas_pegas}/{total_gemas})"
    MensagemTempo = pygame.time.get_ticks() + 2000

def fechar_fenda(nome):
    global MensagemAoColetarItemLabirinto, MensagemTempo
    if nome not in fendas_fechadas:
        fendas_fechadas.append(nome)
    faltam = 3 - len(fendas_fechadas)
    if faltam > 0:
        MensagemAoColetarItemLabirinto = f"Fenda temporal fechada! Só mais {faltam} até atingir estabilidade."
    else:
        MensagemAoColetarItemLabirinto = "Fenda temporal fechada! A linha do tempo está quase estável..."
    MensagemTempo = pygame.time.get_ticks() + 4000

def liberar(destino):
    # destrava o portal do hub que leva para "destino"
    global portais
    portais = [(n, a, True if d == destino else l, d) for n, a, l, d in portais]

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
    for inimigo in inimigos:
        inimigo.reiniciar()

def mover(rect,dx,dy, obstaculos, limite=None): #####função para mover (limite: área onde o retângulo pode ficar)
    rect.x += dx   ####quando o retângulo andar o X vai ser = a dx
    for p in obstaculos: #####laço para rodar tudo que tiver na lista paredes
        if rect.colliderect(p): ###serve pra ver se dois retângulos estão colidindo
            if dx > 0: ## se dx for maior que zero ou seja, estiver andando pra direita
                rect.right = p.left ##### quando colidir, a gente seta a direita do retângulo como a esquerda da parede
            if dx < 0: ## se dx for menor que zero, significa que ta andando pra esquerda
                rect.left = p.right # dai a esquerda do retangulo vira a esquerda da parede

    rect.y += dy ###################### a mesma coisa que rect.x só que serve pro eixo Y
    for p in obstaculos:
        if rect.colliderect(p):
            if dy > 0:
                rect.bottom = p.top
            if dy < 0:
                rect.top = p.bottom

    rect.clamp_ip(limite if limite else tela.get_rect())  # não deixa sair da tela (ou do mundo, no castelo)

def escrever(texto, fonte_usada, cor, centro):
    imagem = fonte_usada.render(texto, True, cor)
    tela.blit(imagem, imagem.get_rect(center=centro))

def escrever_esq(texto, fonte_usada, cor, esquerda_meio):
    # escreve o texto começando na esquerda (em vez de centralizado)
    imagem = fonte_usada.render(texto, True, cor)
    tela.blit(imagem, imagem.get_rect(midleft=esquerda_meio))

def hud():
    # inventário no canto da tela: "Inventário:" seguido das imagens dos itens pegos
    escrever_esq("Inventário:", fonte_inventario, cores["Branco"], (20, 25))
    x = 20 + fonte_inventario.size("Inventário:")[0] + 10
    for item in inventario:
        icone = ICONES_INVENTARIO.get(item.nome)
        if icone:
            tela.blit(icone, (x, 25 - TAM_ICONE // 2))
            x += TAM_ICONE + 6
    escrever_esq(f"Gemas: {gemas_pegas}/{total_gemas}", fonte_inventario, cores["Branco"], (20, 60))

def barra_de_vida():
    fundo = pygame.Rect(LARGURA - 200 - 20, 11, 200, 18)
    cheia = fundo.copy()
    cheia.width = fundo.width * personagem.vida_atual // personagem.vida_maxima
    pygame.draw.rect(tela, cores["Preto"], fundo)
    pygame.draw.rect(tela, cores["Vermelho"], cheia)
    pygame.draw.rect(tela, cores["Branco"], fundo, 2)

def carregar(nome):
    img = pygame.image.load(os.path.join(PASTA, "imagens", "labirinto", nome)).convert_alpha()
    return pygame.transform.scale(img, (Tamanho, Tamanho))

# ícones do inventário (um por nome de item)
TAM_ICONE = 32
def carregar_icone(caminho):
    img = pygame.image.load(caminho).convert_alpha()
    return pygame.transform.scale(img, (TAM_ICONE, TAM_ICONE))

ICONES_INVENTARIO = {
    "Chave": carregar_icone(os.path.join(PASTA, "imagens", "chave.png")),
    "Botas": carregar_icone(os.path.join(PASTA, "imagens", "bota.png")),
}

img_parede = carregar("parede_pre.png")
img_chaos = [carregar("chao_pre1.png"), carregar("chao_pre2.png"), carregar("chao_pre3.png")]
img_espinhos = carregar("espinhos_pre.png")
img_porta = carregar("caverna_pre.png")
img_tocha = carregar("cipo_pre.png")

capa = pygame.image.load(os.path.join(PASTA, "imagens", "capa.png")).convert()
capa = pygame.transform.scale(capa, (LARGURA, ALTURA))  # estica para o tamanho da janela
BOTOES = [pygame.Rect(LARGURA // 2 - 110, 270 - 28 + i * 70, 220, 56) for i in range(2)]  # Jogar e Sair dentro do portal
#principal
OPCOES = ["Jogar", "Sair"]
opcao = 0
estado = "menu"  # "menu", "hub", "labirinto", "castelo", "futuro" ou "segredo"
rodando = True

vida_anterior = personagem.vida_atual

ultimosomdano = 0
while rodando:
    # 1 Eventos
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False #ACABA O LOOP PRINCIPAL
        elif evento.type == pygame.KEYDOWN:
            if estado == "menu":
                if evento.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    opcao = 1 - opcao
                elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if OPCOES[opcao] == "Jogar":
                        estado = "hub"
                        posicionar(INICIO_HUB)
                        tempo_inicio = pygame.time.get_ticks()
                    else:
                        rodando = False #ACABA O LOOP PRINCIPAL
            elif estado == "castelo" and evento.key in (pygame.K_e, pygame.K_RETURN):
                castelo.interagir(personagem)  # conversar / usar objeto / avançar diálogo
            elif estado == "segredo" and evento.key in (pygame.K_e, pygame.K_RETURN):
                sala.interagir(personagem)     # falar com o Moxxie / relógio
            elif estado == "futuro" and evento.key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN):
                futuro.lancar()                # lançar o orbe de volta no boss (ou tentar de novo)
            elif evento.key == pygame.K_ESCAPE:
                if estado in ("labirinto", "castelo", "futuro", "segredo"):
                    if estado == "segredo":
                        sala.parar()
                        posicionar(volta_hub)
                    else:
                        if estado == "labirinto":
                            personagem.restaurar_vida()
                        posicionar(INICIO_HUB)
                    estado = "hub"
                else:
                    estado = "menu"

    # 2 Movimento (setas ou WASD)
    if estado != "menu":
        teclas = pygame.key.get_pressed() #####esse comando serve pra ver qual tecla esta sendo pressionada
        dx = ((teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])) * Velocidade ## direção que ele vai andar vai * pela velocidade (Direção - outra direção pra caso ele apertar as duas, se anularem)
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

        if estado == "hub":
            pygame.mixer.music.stop()
            bloqueados = [area for nome, area, liberado, destino in portais if not liberado]
            mover(personagem.rect, dx, dy, bloqueados + hub.paredes)  # portais travados + paredes e pilares do hub
            for nome, area, liberado, destino in portais:
                if liberado and area.collidepoint(personagem.rect.center):
                    estado = destino
                    if estado == "castelo":
                        castelo.entrar(personagem)
                        pygame.mixer.music.load('sounds/castelo_ambiente.wave')
                        pygame.mixer.music.set_volume(0.3)
                        pygame.mixer.music.play()
                    elif estado == "futuro":
                        futuro.entrar(personagem)
                        pygame.mixer.music.load('sounds/bosssom.mp3')
                        pygame.mixer.music.set_volume(0.3)
                        pygame.mixer.music.play()
                    else:
                        pygame.mixer.music.load('sounds/labirinto_ambiente.wave')
                        pygame.mixer.music.set_volume(0.3)
                        pygame.mixer.music.play()
                        reiniciar_labirinto()
                    break
            segredo = hub.segredo_em(personagem.rect) if estado == "hub" else None
            if segredo:  # entrou numa parede rachada
                tipo, volta_hub = segredo
                salas_secretas.add(tipo)
                sala = SalaSecreta(LARGURA, ALTURA, tipo)
                sala.entrar(personagem)
                estado = "segredo"
        elif estado == "castelo":
            castelo.atualizar(personagem, mover, dx, dy)
            if castelo.tem_chave and not coletaveis["Coletavel_1"].coletado:
                coletar(coletaveis["Coletavel_1"])  # a chave conta como coletável 1
            if castelo.concluido:  # saiu pela porta: volta ao hub e libera a fase 2
                castelo.concluido = False
                estado = "hub"
                posicionar(INICIO_HUB)
                liberar("labirinto")
                fechar_fenda("castelo")
        elif estado == "labirinto":
            mover(personagem.rect, dx, dy, paredes) #chama a função de move

            for inimigo in inimigos:
                inimigo.atualizar(personagem, paredes, MAPA, armadilha)

            if personagem.vida_atual <= 0:
                pygame.mixer.find_channel(True).play(sommorte)
                reiniciar_labirinto()
                MensagemAoColetarItemLabirinto = "Os dinossauros te pegaram! Tente de novo."
                MensagemTempo = pygame.time.get_ticks() + 3000

            for coletavel in coletaveis.values():
                if coletavel.fase == estado:#Vai ver se o coletavel é da fase que ele está
                    if not coletavel.coletado:# verifica se não foi coletado
                        if personagem.rect.colliderect(coletavel.rect):
                            coletar(coletavel)
                            sound1.set_volume(0.5)
                            sound1.play()

            for a in armadilha:
                if a.collidepoint(personagem.rect.center):
                    posicionar(inicio)
                    somteletrans.set_volume(0.2)
                    somteletrans.play()
                    for inimigo in inimigos:
                        inimigo.reiniciar()  # senão o dinossauro te seguiria até o começo

            if saida.collidepoint(personagem.rect.center):
                estado = "hub"
                personagem.restaurar_vida()
                posicionar(INICIO_HUB)
                liberar("futuro")
                fechar_fenda("labirinto")
        elif estado == "futuro":
            futuro.atualizar(personagem, mover, dx, dy)
            if futuro.concluido:  # derrotou o boss: volta ao hub
                futuro.concluido = False
                estado = "hub"
                posicionar(INICIO_HUB)
                fechar_fenda("futuro")
        elif estado == "segredo":
            sala.atualizar(personagem, mover, dx, dy)
            if sala.saiu:
                sala.parar()
                estado = "hub"
                posicionar(volta_hub)

        # gemas: vale para qualquer fase (as posições estão no mundo, então a colisão é igual com ou sem câmera)
        if estado in ("castelo", "labirinto", "futuro"):
            for g in gemas:
                if g.fase == estado and not g.coletado and gema_visivel(g) and personagem.rect.colliderect(g.rect):
                    coletar_gema(g)
                    sound1.play()
    if futuro.vida < vida_futuro_anterior:
        som = sommorte if futuro.vida <= 0 else somdano
        pygame.mixer.find_channel(True).play(som)
    vida_futuro_anterior = futuro.vida
    # 3 Desenhos das areas
    tela.fill(cores["Preto"])###pinta o "fundo" da tela de preto
    t = pygame.time.get_ticks() / 1000   # segundos (animações do hub e das gemas)

    if estado == "menu": 
        tela.blit(capa, (0, 0))  # capa no fundo (o título "TimeStreaks" já está desenhado nela)
        for i, texto in enumerate(OPCOES):
            ativo = (i == opcao)
            cor = cores["Amarelo"] if ativo else (150, 230, 255)  # amarelo no selecionado, ciano claro no outro
            fundo = pygame.Surface(BOTOES[i].size, pygame.SRCALPHA)  # fundo escuro semitransparente para o texto ler bem sobre o portal
            pygame.draw.rect(fundo, (10, 6, 28, 215), fundo.get_rect(), border_radius=28)
            tela.blit(fundo, BOTOES[i].topleft)
            pygame.draw.rect(tela, cor, BOTOES[i], 3, border_radius=28)  # moldura arredondada
            escrever(texto, fonte, cor if ativo else cores["Branco"], BOTOES[i].center)  # texto centralizado no botão
    else:
        if estado == "hub":
            hub.desenhar(tela, portais, resumo_gemas(), t)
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

            for coletavel in coletaveis.values():# Desenha o coletavel só da fase do labirinto por enquanto, só como teste mesmo
                if coletavel.fase == estado:
                    coletavel.DesenharNaTela(tela, cores["Amarelo"])
            for g in gemas:
                if g.fase == "labirinto":
                    g.desenhar_camera(tela, 0, 0, t)

            for inimigo in inimigos:
                inimigo.DesenharNaTela(tela)
                agora = pygame.time.get_ticks()
                if personagem.rect.colliderect(inimigo) and agora - ultimosomdano > 400:
                    somdano.set_volume(0.5)
                    somdano.play()
                    ultimosomdano = agora                

            hud()
            barra_de_vida()

        elif estado == "castelo":
            castelo.desenhar(tela, personagem)  # o castelo desenha o jogador com a câmera
            cam_x, cam_y = castelo.camera(personagem)
            for g in gemas:
                if g.fase == "castelo" and gema_visivel(g):
                    g.desenhar_camera(tela, cam_x, cam_y, t)
            hud() # coletáveis e gemas no castelo
        elif estado == "futuro":
            futuro.desenhar(tela, personagem, [g for g in gemas if g.fase == "futuro"])  # desenha o jogador com a câmera
            hud()
        elif estado == "segredo":
            sala.desenhar(tela, personagem)
        if estado not in ("castelo", "futuro", "segredo"):
            personagem.DesenharNaTela(tela) #desenhar o personagem na tela usando o método DesenharNaTela da função CriarPersonagemDoLabirinto
        if estado == "labirinto":
            for inimigo in inimigos:
                inimigo.DesenharEfeito(tela)  # estrela da mordida
    if pygame.time.get_ticks() < MensagemTempo:
        escrever(MensagemAoColetarItemLabirinto, fonte_inventario, cores["Amarelo"], (LARGURA // 2, ALTURA - 40))
    pygame.display.flip()
    relogio.tick(Fps) #seta o fps do game 
pygame.quit() #### quando acabar o while, ele fecha o pygame