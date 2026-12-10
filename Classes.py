import pygame
import math
import random
from collections import deque

class CriarPersonagemLabirinto():
    def __init__(self, caminho_imagem, largura, tamanho, posicaox, posicaoy):
        self.rect = pygame.Rect(posicaox, posicaoy, largura, tamanho)
        imagem = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência
        self.imagem = pygame.transform.scale(imagem, (largura, tamanho))  # ajusta ao tamanho do retangulo

        self.vida_maxima = 100
        self.vida_atual = self.vida_maxima  # Começa com a vida máxima
        self.tempo_invulneravel = 1000 # o tmepo que fica invulnerável depois de um golpe
        self.invulneravel_ate = 0

    def DesenharNaTela(self, tela):
        agora = pygame.time.get_ticks()
        # pisca enquanto está invulnerável (some a cada 100 ms)
        if agora < self.invulneravel_ate and (agora // 100) % 2 == 0:
            return
        tela.blit(self.imagem, self.rect)  #desenha a imagem na posição do retangulo

    def receber_dano(self, dano):
        self.vida_atual -= dano 
        if self.vida_atual < 0:
            self.vida_atual = 0 

    def levar_golpe(self, dano):
        #dano de inimigo: só vale se não estiver no tempo de proteção
        agora = pygame.time.get_ticks()
        if agora < self.invulneravel_ate:
            return False
        self.receber_dano(dano)
        self.invulneravel_ate = agora + self.tempo_invulneravel
        return True

    def restaurar_vida(self):
        self.vida_atual = self.vida_maxima
        self.invulneravel_ate = 0

class Coletavel():
    def __init__(self, nome, fase, coluna, linha, tamanho_do_mapa, caminho_imagem=None):
        self.nome = nome
        self.fase = fase
        self.coletado = False

        #Posição do coletavel
        x = coluna * tamanho_do_mapa
        y = linha * tamanho_do_mapa

        # guarda o canto superior esquerdo da casa, é onde a imagem vai ser desenhada
        self.pos = (x, y)

        #É o retangulo de colisão dele
        self.rect = pygame.Rect(x + 10, y + 10, 20, 20)

        # começa sem imagem; se o main.py passar um arquivo, carrega abaixo
        self.imagem = None
        if caminho_imagem:
            img = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência da bota
            # ajusta a imagem ao tamanho de uma casa do mapa (40x40)
            self.imagem = pygame.transform.scale(img, (tamanho_do_mapa, tamanho_do_mapa))

    def DesenharNaTela(self, tela, cor):
        if not self.coletado:
            if self.imagem:
                tela.blit(self.imagem, self.pos) # desenha a imagem na casa do coletável

class Inimigo():
    def __init__(self, rota, tamanho, tamanho_sprite, velocidade, lado, imagem_normal, imagem_alerta, imagem_perseguindo,
                 imagem_pulando, imagem_pulando_perseguindo):
        medida = (tamanho_sprite, tamanho_sprite)
        # Imagens dos três estados e dos pulos
        self.imagens = {}
        for nome, caminho in (("patrulhando", imagem_normal), ("alerta", imagem_alerta), ("perseguindo", imagem_perseguindo),
                              ("pulando", imagem_pulando), ("pulando_perseguindo", imagem_pulando_perseguindo)):
            imagem = pygame.image.load(caminho).convert_alpha()
            self.imagens[nome] = pygame.transform.scale(imagem, medida)

        self.rota = rota #Onde ele vai rondar
        self.tamanho = tamanho
        self.lado = lado
        self.rect = pygame.Rect((0, 0), medida)

        self.velocidade = velocidade
        self.velocidade_perseguindo = 3.0

        self.dano = 20

        #Pulo
        self.altura_maxima_pulo = 18  # quantos pixels ele sobe no ponto mais alto

        #Visão e comportamento
        self.alcance_visao = tamanho * 5        # patrulha olhando só para frente
        self.alcance_perseguindo = tamanho * 7  # persegue vc para todos os lados
        self.alcance_perto = tamanho * 1.5      # percebe por estar muito perto
        self.angulo_visao = 45                  # é a visão de patrulha em graus
        self.tempo_alerta = 200                 # entra em alerta
        self.tempo_memoria = 1000               # continua sabendo onde vc está depois de te perder
        self.tempo_busca = 4000                 # tempo sem te ver até desistir

        self.reiniciar()

    def reiniciar(self):
        # volta ao começo da sua rota inicial
        self.casa = self.rota[0]   # casa de onde está saindo
        self.proxima = None        # casa vizinha para onde está indo
        self.x, self.y = self.centro_da_casa(self.casa)
        self.rect.center = (round(self.x), round(self.y))
        self.indice_rota = 1 % len(self.rota)

        self.altura_pulo = 0            # 0 = no chão
        self.virado_esquerda = False    # as imagens originais olham para a direita

        coluna, linha = self.rota[self.indice_rota]
        self.olhar_para(coluna - self.casa[0], linha - self.casa[1])

        self.inicio_alerta = 0
        self.visto_em = 0
        self.destino = None        # última casa onde o jogador foi percebido
        self.casa_anterior = None  # usada na busca, para não ficar indo e voltando
        self.mudar_estado("patrulhando")

    def mudar_estado(self, novo_estado):
        self.estado = novo_estado
        self.imagem = self.imagens[novo_estado]

    def centro_da_casa(self, casa):
        meio = self.tamanho // 2
        return casa[0] * self.tamanho + meio, casa[1] * self.tamanho + meio

    def casa_do_ponto(self, ponto):
        return ponto[0] // self.tamanho, ponto[1] // self.tamanho

    def olhar_para(self, dx, dy):
        distancia = math.hypot(dx, dy)
        if distancia > 0:
            self.direcao = (dx / distancia, dy / distancia)
        # só vira o desenho quando há movimento para os lados
        if dx != 0:
            self.virado_esquerda = dx < 0

    # Visão
    def linha_de_visao_livre(self, personagem, paredes):
        # clipline devolve algo (verdadeiro) se a linha cruza o retângulo
        for parede in paredes:
            if parede.clipline(self.rect.center, personagem.rect.center):
                return False
        return True

    def jogador_visivel(self, personagem, paredes):
        dx = personagem.rect.centerx - self.rect.centerx
        dy = personagem.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)

        atento = self.estado != "patrulhando"
        alcance = self.alcance_perseguindo if atento else self.alcance_visao
        if distancia > alcance:
            return False

        # patrulhando e longe: o jogador precisa estar dentro do campo de visão na frente
        if not atento and distancia > self.alcance_perto:
            produto = (dx * self.direcao[0] + dy * self.direcao[1]) / distancia
            if produto < math.cos(math.radians(self.angulo_visao)):
                return False

        return self.linha_de_visao_livre(personagem, paredes)

    # caminho
    def vizinhos(self, casa, mapa, meio_mapa):
        x, y = casa
        for vx, vy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if vy < 0 or vy >= len(mapa) or vx < 0 or vx >= len(mapa[vy]):
                continue
            if mapa[vy][vx] == "#":
                continue
            if self.lado == "esquerda" and vx >= meio_mapa:
                continue
            if self.lado == "direita" and vx < meio_mapa:
                continue
            yield (vx, vy)

    def buscar_caminho(self, inicio, destino, mapa, meio_mapa):
        # vai até a casa alcançável mais próxima dele
        fila = deque([inicio])
        anteriores = {inicio: None}
        melhor = inicio
        menor = abs(inicio[0] - destino[0]) + abs(inicio[1] - destino[1])

        while fila:
            atual = fila.popleft()
            falta = abs(atual[0] - destino[0]) + abs(atual[1] - destino[1])
            if falta < menor:
                melhor, menor = atual, falta
            if atual == destino:
                break
            for vizinho in self.vizinhos(atual, mapa, meio_mapa):
                if vizinho not in anteriores:
                    anteriores[vizinho] = atual
                    fila.append(vizinho)

        caminho = []
        atual = melhor
        while atual is not None:
            caminho.append(atual)
            atual = anteriores[atual]
        caminho.reverse()
        return caminho

    #movimento 
    def dar_passo(self, velocidade):
        # anda em direção a casa vizinha escolhida
        alvo_x, alvo_y = self.centro_da_casa(self.proxima)
        dx, dy = alvo_x - self.x, alvo_y - self.y
        distancia = math.hypot(dx, dy)
        self.olhar_para(dx, dy)

        if distancia <= velocidade:  # chegou
            self.x, self.y = alvo_x, alvo_y
            self.casa_anterior = self.casa
            self.casa = self.proxima
            self.proxima = None
        else:
            self.x += dx / distancia * velocidade
            self.y += dy / distancia * velocidade
        self.rect.center = (round(self.x), round(self.y))

    def mover_para(self, destino, velocidade, mapa, meio_mapa):
        # devolve False se já está o mais perto possível do destino
        if self.proxima is None:
            caminho = self.buscar_caminho(self.casa, destino, mapa, meio_mapa)
            if len(caminho) < 2:
                return False
            self.proxima = caminho[1]
        else:
            # está entre duas casas: se o destino ficou para trás, dá meia-volta na hora
            caminho = self.buscar_caminho(self.proxima, destino, mapa, meio_mapa)
            if len(caminho) > 1 and caminho[1] == self.casa:
                self.casa, self.proxima = self.proxima, self.casa
        self.dar_passo(velocidade)
        return True

    def patrulhar(self, mapa, meio_mapa):
        if self.proxima is None and self.casa == self.rota[self.indice_rota]:
            self.indice_rota = (self.indice_rota + 1) % len(self.rota)
        self.mover_para(self.rota[self.indice_rota], self.velocidade, mapa, meio_mapa)

    def procurar(self, mapa, meio_mapa):
        # chegou onde viu o jogador pela última vez e continua explorando os corredores
        if self.proxima is None:
            opcoes = list(self.vizinhos(self.casa, mapa, meio_mapa))
            if len(opcoes) > 1 and self.casa_anterior in opcoes:
                opcoes.remove(self.casa_anterior)
            if not opcoes:
                return
            self.proxima = random.choice(opcoes)
        self.dar_passo(self.velocidade_perseguindo)

    def voltar_para_rota(self, mapa, meio_mapa):
        #escolhe o ponto da rota com o caminho mais curto a partir de onde está
        inicio = self.proxima or self.casa
        distancias = [len(self.buscar_caminho(inicio, ponto, mapa, meio_mapa)) for ponto in self.rota]
        self.indice_rota = distancias.index(min(distancias))
        self.mudar_estado("patrulhando")

    # pulo
    def atualizar_pulo(self, armadilhas):
        # a altura depende de quão perto o dinossauro está do centro de uma armadilha:
        # a uma casa de distância = 0 (chão); bem em cima = altura máxima
        self.altura_pulo = 0
        for armadilha in armadilhas:
            distancia = math.hypot(self.x - armadilha.centerx, self.y - armadilha.centery)
            if distancia < self.tamanho:
                proporcao = distancia / self.tamanho
                self.altura_pulo = round(self.altura_maxima_pulo * (1 - proporcao ** 2))
                break

    #  comportamento 
    def atualizar(self, personagem, paredes, mapa, meio_mapa, armadilhas):
        agora = pygame.time.get_ticks()
        visivel = self.jogador_visivel(personagem, paredes)
        encostou = self.rect.colliderect(personagem.rect.inflate(4, 4))
        casa_jogador = self.casa_do_ponto(personagem.rect.center)

        if visivel or encostou:
            self.visto_em = agora
            self.destino = casa_jogador

        # Estado 1: patrulhando
        if self.estado == "patrulhando":
            if encostou:
                self.mudar_estado("perseguindo")
            elif visivel:
                self.mudar_estado("alerta")
                self.inicio_alerta = agora
            else:
                self.patrulhar(mapa, meio_mapa)

        # Estado 2: alerta
        elif self.estado == "alerta":
            self.olhar_para(personagem.rect.centerx - self.x, personagem.rect.centery - self.y)
            if encostou or agora - self.inicio_alerta >= self.tempo_alerta:
                self.mudar_estado("perseguindo")

        # Estado 3: perseguindo
        elif self.estado == "perseguindo":
            sem_ver = agora - self.visto_em
            if sem_ver >= self.tempo_busca:
                self.voltar_para_rota(mapa, meio_mapa)
            else:
                if sem_ver <= self.tempo_memoria:
                    self.destino = casa_jogador
                if self.destino is None:
                    self.procurar(mapa, meio_mapa)
                elif not self.mover_para(self.destino, self.velocidade_perseguindo, mapa, meio_mapa):
                    if not visivel:
                        self.destino = None  #chegou e não achou, começa a procurar

        self.atualizar_pulo(armadilhas)

        # Dano
        if self.rect.colliderect(personagem.rect.inflate(4, 4)):
            personagem.levar_golpe(self.dano)

    def DesenharNaTela(self, tela):
        imagem = self.imagem
        if self.altura_pulo > 0:
            # troca para a imagem de pulo
            if self.estado == "patrulhando":
                imagem = self.imagens["pulando"]
            elif self.estado == "perseguindo":
                imagem = self.imagens["pulando_perseguindo"]

            # sombra no chão: diminui quanto mais alto o dinossauro está
            largura = self.rect.width - self.altura_pulo
            sombra = pygame.Surface((largura, 6), pygame.SRCALPHA)
            pygame.draw.ellipse(sombra, (0, 0, 0, 110), sombra.get_rect())
            tela.blit(sombra, sombra.get_rect(center=(self.rect.centerx, self.rect.bottom - 2)))

        if self.virado_esquerda:
            imagem = pygame.transform.flip(imagem, True, False)  # espelha na horizontal

        # só o desenho sobe, o self.rect (colisão) continua no chão
        tela.blit(imagem, self.rect.move(0, -self.altura_pulo))
