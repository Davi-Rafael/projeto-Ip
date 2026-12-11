from Constantes import cores
import pygame
import math
import os
from collections import deque

class CriarPersonagemLabirinto():
    def __init__(self, caminho_imagem, largura, tamanho, posicaox, posicaoy):
        self.rect = pygame.Rect(posicaox, posicaoy, largura, tamanho)
        imagem = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência
        self.imagem = pygame.transform.scale(imagem, (largura, tamanho))  # ajusta ao tamanho do retangulo

        self.vida_maxima = 100
        self.vida_atual = self.vida_maxima  # começa com a vida máxima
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
    def __init__(self, nome, fase, coluna, linha, tamanho_do_mapa, caminho_imagem = None):
        self.nome = nome
        self.fase = fase
        self.coletado = False

        #posição do coletavel
        x = coluna * tamanho_do_mapa
        y = linha * tamanho_do_mapa

        # guarda o canto superior esquerdo da casa, é onde a imagem vai ser desenhada
        self.pos = (x, y)

        #é o retangulo de colisão dele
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
    def __init__(self, rota, tamanho, tamanho_sprite, velocidade, pasta_imagens):
        medida = (tamanho_sprite, tamanho_sprite)

        def carregar(nome, escala = medida):
            imagem = pygame.image.load(os.path.join(pasta_imagens, nome + ".png")).convert_alpha()
            return pygame.transform.scale(imagem, escala) if escala else imagem

        # imagens paradas (as que já existiam)
        self.img_alerta = carregar("dino_alerta")
        self.img_pulando = carregar("dino_pulando")
        self.img_pulando_perseguindo = carregar("dino_pulando_perseguindo")

        # animações: cada uma é uma lista de quadros
        self.anim_andando = [carregar(f"dino_andando_{i}") for i in range(4)]
        self.anim_correndo = [carregar(f"dino_correndo_{i}") for i in range(6)]
        self.anim_atacando = [carregar(f"dino_atacando_{i}") for i in range(4)]
        self.anim_confuso = [carregar(f"dino_confuso_{i}") for i in range(2)]

        # efeitos (ficam no tamanho original do png)
        self.img_interrogacao = carregar("interrogacao", None)
        self.anim_impacto = [carregar(f"impacto_{i}", None) for i in range(2)]

        self.rota = rota #onde ele vai rondar
        self.tamanho = tamanho
        self.rect = pygame.Rect((0, 0), medida)

        self.velocidade = velocidade
        self.velocidade_perseguindo = 2.5       # antes era 3.0

        self.dano = 20

        #pulo
        self.altura_maxima_pulo = 18  # quantos pixels ele sobe no ponto mais alto

        #visão e comportamento
        self.alcance_visao = tamanho * 5        # patrulha olhando só para frente
        self.alcance_perseguindo = tamanho * 7  # persegue vc para todos os lados
        self.alcance_perto = tamanho * 1.5      # percebe por estar muito perto
        self.angulo_visao = 45                  # é a visão de patrulha em graus
        self.tempo_alerta = 200                 # entra em alerta
        self.tempo_memoria = 1000               # continua sabendo onde vc está depois de te perder
        self.tempo_busca = 4000                 # tempo sem te ver até desistir
        self.tempo_confuso = 2000               # quanto tempo fica confuso antes de voltar a patrulhar

        #animação
        self.pixels_por_quadro_andando = 7      # a cada 7 pixels andados troca a perna
        self.pixels_por_quadro_correndo = 8
        self.tempo_quadro_ataque = 100          # milissegundos de cada quadro da mordida
        self.avanco_ataque = (-3, 6, 6, 1)      # quanto o desenho recua/avança em cada quadro

        self.reiniciar()

    def reiniciar(self):
        # volta ao começo da sua rota inicial
        self.casa = self.rota[0]   # casa de onde está saindo
        self.proxima = None        # casa vizinha para onde está indo
        self.x, self.y = self.centro_da_casa(self.casa)
        self.rect.center = (round(self.x), round(self.y))
        self.indice_rota = 1 % len(self.rota)

        self.altura_pulo = 0 # 0 está no chão
        self.virado_esquerda = False

        coluna, linha = self.rota[self.indice_rota]
        self.olhar_para(coluna - self.casa[0], linha - self.casa[1])

        self.inicio_alerta = 0
        self.visto_em = 0
        self.destino = None #última casa em que o jogador foi percebido

        self.distancia_andada = 0  # controla qual quadro das pernas aparece
        self.direcao_ataque = (1, 0)
        self.golpe_aplicado = False
        self.acertou = False
        self.ponto_impacto = (0, 0)
        self.mudar_estado("patrulhando")

    def mudar_estado(self, novo_estado):
        self.estado = novo_estado
        self.inicio_estado = pygame.time.get_ticks()
        self.vez_de_olhar = 0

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

    # visão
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

        # patrulhando ou confuso ele só enxerga para onde está olhando
        atento = self.estado not in ("patrulhando", "confuso")
        alcance = self.alcance_perseguindo if atento else self.alcance_visao
        if distancia > alcance:
            return False

        # distraído e longe: o jogador precisa estar dentro do campo de visão na frente
        if not atento and distancia > self.alcance_perto:
            produto = (dx * self.direcao[0] + dy * self.direcao[1]) / distancia
            if produto < math.cos(math.radians(self.angulo_visao)):
                return False

        return self.linha_de_visao_livre(personagem, paredes)

    # caminho
    def vizinhos(self, casa, mapa):
        x, y = casa
        for vx, vy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if vy < 0 or vy >= len(mapa) or vx < 0 or vx >= len(mapa[vy]):
                continue
            if mapa[vy][vx] == "#":
                continue
            yield (vx, vy)

    def buscar_caminho(self, inicio, destino, mapa):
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
            for vizinho in self.vizinhos(atual, mapa):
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
        self.distancia_andada += min(distancia, velocidade)  #faz as pernas mexerem

        if distancia <= velocidade:  # chegou
            self.x, self.y = alvo_x, alvo_y
            self.casa = self.proxima
            self.proxima = None
        else:
            self.x += dx / distancia * velocidade
            self.y += dy / distancia * velocidade
        self.rect.center = (round(self.x), round(self.y))

    def mover_para(self, destino, velocidade, mapa):
        # devolve false se já está o mais perto possível do destino
        if self.proxima is None:
            caminho = self.buscar_caminho(self.casa, destino, mapa)
            if len(caminho) < 2:
                return False
            self.proxima = caminho[1]
        else:
            # está entre duas casas: se o destino ficou para trás, dá meia-volta na hora
            caminho = self.buscar_caminho(self.proxima, destino, mapa)
            if len(caminho) > 1 and caminho[1] == self.casa:
                self.casa, self.proxima = self.proxima, self.casa
        self.dar_passo(velocidade)
        return True

    def patrulhar(self, mapa):
        if self.proxima is None and self.casa == self.rota[self.indice_rota]:
            self.indice_rota = (self.indice_rota + 1) % len(self.rota)
        self.mover_para(self.rota[self.indice_rota], self.velocidade, mapa)

    def voltar_para_rota(self, mapa):
        #escolhe o ponto da rota com o caminho mais curto a partir de onde está
        inicio = self.proxima or self.casa
        distancias = [len(self.buscar_caminho(inicio, ponto, mapa)) for ponto in self.rota]
        self.indice_rota = distancias.index(min(distancias))
        self.mudar_estado("patrulhando")

    # confusão
    def olhar_ao_redor(self, agora):
        # vira a cabeça do lado pro outro, procurando o jogador
        vez = (agora - self.inicio_estado) // 500   # muda a cada meio segundo
        if vez != self.vez_de_olhar:
            self.vez_de_olhar = vez
            self.olhar_para(1 if self.virado_esquerda else -1, 0)

    # ataque
    def iniciar_ataque(self, personagem):
        dx = personagem.rect.centerx - self.x
        dy = personagem.rect.centery - self.y
        self.olhar_para(dx, dy)
        self.direcao_ataque = self.direcao
        self.golpe_aplicado = False
        self.acertou = False
        self.mudar_estado("atacando")

    def atacar(self, personagem, agora):
        passou = agora - self.inicio_estado

        # o dano acontece junto com o quadro da mordida
        if not self.golpe_aplicado and passou >= self.tempo_quadro_ataque:
            self.golpe_aplicado = True
            self.acertou = personagem.levar_golpe(self.dano)
            self.ponto_impacto = personagem.rect.center
        if passou >= self.tempo_quadro_ataque * len(self.anim_atacando):
            self.mudar_estado("perseguindo")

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
    def atualizar(self, personagem, paredes, mapa, armadilhas):
        agora = pygame.time.get_ticks()
        visivel = self.jogador_visivel(personagem, paredes)
        encostou = self.rect.colliderect(personagem.rect.inflate(4, 4))
        casa_jogador = self.casa_do_ponto(personagem.rect.center)

        if visivel or encostou:
            self.visto_em = agora
            self.destino = casa_jogador

        # estado 1: patrulhando
        if self.estado == "patrulhando":
            if encostou:
                self.mudar_estado("perseguindo")
            elif visivel:
                self.mudar_estado("alerta")
                self.inicio_alerta = agora
            else:
                self.patrulhar(mapa)

        # estado 2: alerta
        elif self.estado == "alerta":
            self.olhar_para(personagem.rect.centerx - self.x, personagem.rect.centery - self.y)
            if encostou or agora - self.inicio_alerta >= self.tempo_alerta:
                self.mudar_estado("perseguindo")

        # estado 3: perseguindo
        elif self.estado == "perseguindo":
            sem_ver = agora - self.visto_em
            if sem_ver >= self.tempo_busca:
                self.mudar_estado("confuso")
            else:
                if sem_ver <= self.tempo_memoria:
                    self.destino = casa_jogador
                chegou = not self.mover_para(self.destino, self.velocidade_perseguindo, mapa)
                if chegou and not visivel:
                    self.mudar_estado("confuso")  # foi até onde te viu e não achou

        # estado 4: confuso
        elif self.estado == "confuso":
            if encostou:
                self.mudar_estado("perseguindo")
            elif visivel:
                self.mudar_estado("alerta")
                self.inicio_alerta = agora
            elif agora - self.inicio_estado >= self.tempo_confuso:
                self.voltar_para_rota(mapa)
            else:
                self.olhar_ao_redor(agora)

        # estado 5: atacando (fica parado dando a mordida)
        elif self.estado == "atacando":
            self.atacar(personagem, agora)

        self.atualizar_pulo(armadilhas)

        # começa um ataque se tiver encostado nele e o jogador já pode levar dano de novo
        if (self.estado == "perseguindo" and agora >= personagem.invulneravel_ate
                and self.rect.colliderect(personagem.rect.inflate(4, 4))):
            self.iniciar_ataque(personagem)

    # desenho
    def quadro_do_ataque(self):
        passou = pygame.time.get_ticks() - self.inicio_estado
        return min(passou // self.tempo_quadro_ataque, len(self.anim_atacando) - 1)

    def imagem_atual(self):
        agora = pygame.time.get_ticks()
        if self.estado == "atacando":
            return self.anim_atacando[self.quadro_do_ataque()]
        if self.estado == "alerta":
            return self.img_alerta
        if self.estado == "confuso":
            return self.anim_confuso[(agora // 300) % len(self.anim_confuso)]
        if self.estado == "patrulhando":
            if self.altura_pulo > 0:
                return self.img_pulando
            quadro = int(self.distancia_andada // self.pixels_por_quadro_andando)
            return self.anim_andando[quadro % len(self.anim_andando)]

        # perseguindo
        if self.altura_pulo > 0:
            return self.img_pulando_perseguindo
        quadro = int(self.distancia_andada // self.pixels_por_quadro_correndo)
        return self.anim_correndo[quadro % len(self.anim_correndo)]

    def DesenharNaTela(self, tela):
        imagem = self.imagem_atual()
        if self.altura_pulo > 0:
            # sombra no chão: diminui quanto mais alto o dinossauro está
            largura = self.rect.width - self.altura_pulo
            sombra = pygame.Surface((largura, 6), pygame.SRCALPHA)
            pygame.draw.ellipse(sombra, cores["Sombra Dinossauro"], sombra.get_rect())
            tela.blit(sombra, sombra.get_rect(center = (self.rect.centerx, self.rect.bottom - 2)))

        if self.virado_esquerda:
            imagem = pygame.transform.flip(imagem, True, False)  # espelha na horizontal

        # o dinossauro recua e avança na direção do jogador, tipo dando um bote
        avanco_x = avanco_y = 0
        if self.estado == "atacando":
            avanco = self.avanco_ataque[self.quadro_do_ataque()]
            avanco_x = round(self.direcao_ataque[0] * avanco)
            avanco_y = round(self.direcao_ataque[1] * avanco)

        # só o desenho se mexe, o self.rect (colisão) continua no chão
        posicao = self.rect.move(avanco_x, avanco_y - self.altura_pulo)
        tela.blit(imagem, posicao)

        if self.estado == "confuso":
            # a "?" em cima
            balanco = (pygame.time.get_ticks() // 250) % 2 * 2
            x = posicao.right - 10 if self.virado_esquerda else posicao.left + 3
            tela.blit(self.img_interrogacao, (x, posicao.top - 3 - balanco))

    def DesenharEfeito(self, tela):
        # estrela da mordida
        if self.estado == "atacando" and self.acertou:
            quadro = self.quadro_do_ataque()
            if quadro in (1, 2):
                imagem = self.anim_impacto[quadro - 1]
                tela.blit(imagem, imagem.get_rect(center = self.ponto_impacto))
