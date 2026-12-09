import pygame
from Constantes import cores, Tamanho, Fps, Velocidade, Margem, MAPA, SAIDA, PORTAIS, INICIO_HUB
from Classes import CriarPersonagemLabirinto, Coletavel, Inimigo
from castelo import Castelo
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

meio_mapa = len(MAPA[0]) // 2
#imagens dos guardas no labirinto (normal, alerta e perseguindo)
imagem_guarda_normal = os.path.join(PASTA, "imagens", "guardas do labirinto", "guarda_normal.png")
imagem_guarda_alerta = os.path.join(PASTA, "imagens", "guardas do labirinto", "guarda_alerta.png")
imagem_guarda_perseguindo = os.path.join(PASTA, "imagens", "guardas do labirinto", "guarda_perseguindo.png")
#Inimigos do labirinto
inimigos = [Inimigo(10, 9, Tamanho, lado, lado, 1.0, "esquerda", imagem_guarda_normal, imagem_guarda_alerta, imagem_guarda_perseguindo, 5, 13),
            Inimigo(28, 9, Tamanho, lado, lado, 1.0, "direita", imagem_guarda_normal, imagem_guarda_alerta, imagem_guarda_perseguindo, 27, 33),
            Inimigo(27, 13, Tamanho, lado, lado, 1.0, "direita", imagem_guarda_normal, imagem_guarda_alerta, imagem_guarda_perseguindo, 23, 31)]

castelo = Castelo(LARGURA, ALTURA)  # fase 1 (castelo); precisa vir depois do set_mode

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

def posicionar(casa):
    personagem.rect.topleft = (casa[0] * Tamanho + Margem, casa[1] * Tamanho + Margem)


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

def carregar(nome):
    img = pygame.image.load(os.path.join(PASTA, "imagens", nome)).convert_alpha()
    return pygame.transform.scale(img, (Tamanho, Tamanho))

img_parede = carregar("parede1.png")
img_chaos = [carregar("chao1.png"), carregar("chao2.png"), carregar("chao3.png")]
img_espinhos = carregar("espinhos.png")
img_porta = carregar("porta.png")
img_tocha = carregar("tocha1.png")
#principal
OPCOES = ["Jogar", "Sair"]
opcao = 0
estado = "menu"  # "menu", "hub" ou "labirinto"
rodando = True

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
                    else:
                        rodando = False #ACABA O LOOP PRINCIPAL
            elif estado == "castelo" and evento.key in (pygame.K_e, pygame.K_RETURN):
                castelo.interagir(personagem)  # conversar / usar objeto / avançar diálogo
            elif evento.key == pygame.K_ESCAPE:
                if estado in ("labirinto", "castelo"):
                    estado = "hub"
                    posicionar(INICIO_HUB)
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
            bloqueados = [area for nome, area, liberado, destino in portais if not liberado]
            mover(personagem.rect, dx, dy, bloqueados)
            for nome, area, liberado, destino in portais:
                if liberado and area.collidepoint(personagem.rect.center):
                    estado = destino
                    if estado == "castelo":
                        castelo.entrar(personagem)
                    else:
                        posicionar(inicio)
                    break
        elif estado == "castelo":
            castelo.atualizar(personagem, mover, dx, dy)
            if castelo.tem_chave and not coletaveis["Coletavel_1"].coletado:
                coletar(coletaveis["Coletavel_1"])  # a chave conta como coletável 1
            if castelo.concluido:  # saiu pela porta: volta ao hub e libera a fase 2
                castelo.concluido = False
                estado = "hub"
                posicionar(INICIO_HUB)
                portais = [(n, a, True if d == "labirinto" else l, d) for n, a, l, d in portais]
        elif estado == "labirinto":
            mover(personagem.rect, dx, dy, paredes) #chama a função de move

            for inimigo in inimigos:
                    inimigo.atualizar(personagem, paredes, MAPA, meio_mapa, tela)

            for coletavel in coletaveis.values():
                if coletavel.fase == estado:#Vai ver se o coletavel é da fase que ele está
                    if not coletavel.coletado:# verifica se não foi coletado
                        if personagem.rect.colliderect(coletavel.rect):
                            coletar(coletavel)

            for a in armadilha:
                if a.collidepoint(personagem.rect.center):
                    posicionar(inicio)
                    
            if saida.collidepoint(personagem.rect.center):
                estado = "hub"
                posicionar(INICIO_HUB)

    # 3 Desenhos das areas
    tela.fill(cores["Preto"])###pinta o "fundo" da tela de preto

    if estado == "menu": 
        escrever("TimeStreaks", fonte_titulo, cores["Branco"], (LARGURA // 2, 180))
        for i, texto in enumerate(OPCOES):
            cor = cores["Amarelo"] if i == opcao else cores["Branco"]
            escrever(texto, fonte, cor, (LARGURA // 2, 320 + i * 60))
    else:
        if estado == "hub":
            for nome, area, liberado, destino in portais:
                cor = cores["Dourado"] if liberado else cores["Cinza"]
                pygame.draw.rect(tela, cor, area)
                escrever(nome, fonte, cor, (area.centerx, area.top - 25))
            escrever(f"Coletáveis: {coletaveis_pegos}/{total_coletaveis}", fonte_inventario, cores["Branco"], (150, 25))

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
                        tela.blit(img_espinhos, posica) # espinhos no lugar do bloco amarelo
                    else:
                        tela.blit(rnd.choice(img_chaos), posica) # chão medieval no lugar do preto

            tela.blit(img_porta, saida.topleft) ### porta de madeira na saída

            for coletavel in coletaveis.values():# Desenha o coletavel só da fase do labirinto por enquanto, só como teste mesmo
                if coletavel.fase == estado:
                    coletavel.DesenharNaTela(tela, cores["Amarelo"])
            escrever(f"Coletáveis: {coletaveis_pegos}/{total_coletaveis}", fonte_inventario, cores["Branco"], (150, 25))
            
            for inimigo in inimigos:
                inimigo.DesenharNaTela(tela)

        elif estado == "castelo":
            castelo.desenhar(tela, personagem)  # o castelo desenha o jogador com a câmera
            escrever(f"Coletáveis: {coletaveis_pegos}/{total_coletaveis}", fonte_inventario, cores["Branco"], (150, 25)) # coletáveis no castelo
        if estado != "castelo":
            personagem.DesenharNaTela(tela) #desenhar o personagem na tela usando o método DesenharNaTela da função CriarPersonagemDoLabirinto
    if pygame.time.get_ticks() < MensagemTempo:
        escrever(MensagemAoColetarItemLabirinto, fonte_inventario, cores["Amarelo"], (LARGURA // 2, ALTURA - 40))
    pygame.display.flip()
    relogio.tick(Fps) #seta o fps do game 
pygame.quit() #### quando acabar o while, ele fecha o pygame