import pygame
import math

class CriarPersonagemLabirinto():
    def __init__(self, caminho_imagem, largura, tamanho, posicaox, posicaoy):
        self.rect = pygame.Rect(posicaox, posicaoy, largura, tamanho)
        imagem = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência
        self.imagem = pygame.transform.scale(imagem, (largura, tamanho))  # ajusta ao tamanho do retangulo
        self.vida_maxima = 100
        self.vida_atual = self.vida_maxima  # Inicializa a vida atual como a vida máxima

    def DesenharNaTela(self, tela):
        tela.blit(self.imagem, self.rect)  # desenha a imagem na posição do retangulo

    def receber_dano(self, dano):
        self.vida_atual -= dano  # Subtrai o dano da vida atual
        if self.vida_atual < 0:
            self.vida_atual = 0  # Garante que a vida não fique negativa

# Classe para criar o retângulo / personagem que vai andar pelo labirinto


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
    def __init__(self, coluna, linha, tamanho, posicaox, posicaoy, velocidade, lado, imagem_normal, imagem_alerta, imagem_perseguindo, inicio_patrulha, fim_patrulha):
        # Imagens dos três estados
        normal = pygame.image.load(imagem_normal).convert_alpha()
        alerta = pygame.image.load(imagem_alerta).convert_alpha()
        perseguindo = pygame.image.load(imagem_perseguindo).convert_alpha()

        self.imagens = {
            "patrulhando": pygame.transform.scale(normal, (posicaox, posicaoy)),
            "alerta": pygame.transform.scale(alerta, (posicaox, posicaoy)),
            "perseguindo": pygame.transform.scale(perseguindo, (posicaox, posicaoy))}
        
        x = coluna * tamanho
        y = linha * tamanho
        self.rect = pygame.Rect(x + 5, y + 5, posicaox, posicaoy)

        self.tamanho = tamanho
        self.velocidade = velocidade
        self.velocidade_perseguindo = 2.0
        self.lado = lado

        self.estado = "patrulhando"
        self.imagem = self.imagens[self.estado]

        # Dano
        self.dano = 5
        self.ultimo_dano = 0
        self.tempo_entre_danos = 1000

        # Patrulha
        self.inicio_patrulha = inicio_patrulha * tamanho + tamanho // 2
        self.fim_patrulha = fim_patrulha * tamanho + tamanho // 2

        if self.rect.centerx < self.fim_patrulha:
            self.direcao = 1
        else:
            self.direcao = -1

        #Visão e comportamento
        self.alcance_visao = tamanho * 5
        self.angulo_visao = 35  # metade dos 70 graus
        self.tempo_alerta = 600
        self.tempo_busca = 2500

        self.inicio_alerta = 0
        self.inicio_busca = 0
        self.ultimo_local_jogador = None

        #Controle do caminho durante a perseguição
        self.caminho = []
        self.ultima_busca = 0
        self.intervalo_busca = 200

    def mudar_estado(self, novo_estado):
        self.estado = novo_estado
        self.imagem = self.imagens[novo_estado]

    def patrulhar(self):
        self.rect.x += round(self.velocidade * self.direcao)

        if self.rect.centerx >= self.fim_patrulha:
            self.rect.centerx = self.fim_patrulha
            self.direcao = -1
        elif self.rect.centerx <= self.inicio_patrulha:
            self.rect.centerx = self.inicio_patrulha
            self.direcao = 1

    def linha_de_visao_livre(self, personagem, paredes):
        inicio_x, inicio_y = self.rect.center
        fim_x, fim_y = personagem.rect.center

        distancia = math.hypot(fim_x - inicio_x, fim_y - inicio_y)
        passos = max(1, int(distancia / 4))

        for i in range(1, passos):
            x = inicio_x + (fim_x - inicio_x) * i / passos
            y = inicio_y + (fim_y - inicio_y) * i / passos

            for parede in paredes:
                if parede.collidepoint(x, y):
                    return False

        return True
    def jogador_visivel(self, personagem, paredes):
        dx = personagem.rect.centerx - self.rect.centerx
        dy = personagem.rect.centery - self.rect.centery

        distancia = math.hypot(dx, dy)

        # Verifica se o jogador está dentro do alcance
        if distancia > self.alcance_visao or distancia == 0:
            return False

        # Verifica se o jogador está à frente do guarda
        produto = (dx * self.direcao) / distancia
        limite = math.cos(math.radians(self.angulo_visao))

        if produto < limite:
            return False

        # Verifica se alguma parede bloqueia a visão
        if not self.linha_de_visao_livre(personagem, paredes):
            return False

        return True
    def buscar_caminho(self, destino, mapa, meio_mapa):
        inicio = (
            self.rect.centerx // self.tamanho,
            self.rect.centery // self.tamanho
        )

        destino = (
            destino[0] // self.tamanho,
            destino[1] // self.tamanho
        )

        fila = [inicio]
        anteriores = {inicio: None}

        while fila:
            atual = fila.pop(0)

            if atual == destino:
                break

            x, y = atual

            vizinhos = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]

            for vx, vy in vizinhos:
                if vy < 0 or vy >= len(mapa):
                    continue
                if vx < 0 or vx >= len(mapa[vy]):
                    continue
                if mapa[vy][vx] == "#":
                    continue
                if self.lado == "esquerda" and vx >= meio_mapa:
                    continue
                if self.lado == "direita" and vx < meio_mapa:
                    continue

                vizinho = (vx, vy)

                if vizinho not in anteriores:
                    anteriores[vizinho] = atual
                    fila.append(vizinho)

        if destino not in anteriores:
            self.caminho = []
            return

        caminho = []
        atual = destino

        while atual is not None:
            caminho.append(atual)
            atual = anteriores[atual]

        caminho.reverse()
        self.caminho = caminho

    def mover_perseguindo(self, paredes, tela):
        if len(self.caminho) < 2:
            return

        proxima_casa = self.caminho[1]
        destino_x = proxima_casa[0] * self.tamanho + self.tamanho // 2
        destino_y = proxima_casa[1] * self.tamanho + self.tamanho // 2

        dx = destino_x - self.rect.centerx
        dy = destino_y - self.rect.centery

        distancia = math.hypot(dx, dy)

        if distancia == 0:
            return
        movimento_x = round(dx / distancia * self.velocidade_perseguindo)
        movimento_y = round(dy / distancia * self.velocidade_perseguindo)
        if movimento_x == 0 and dx != 0:
            movimento_x = 1 if dx > 0 else -1
        if movimento_y == 0 and dy != 0:
            movimento_y = 1 if dy > 0 else -1
        if dx > 0:
            self.direcao = 1
        elif dx < 0:
            self.direcao = -1

        self.rect.x += movimento_x

        for parede in paredes:
            if self.rect.colliderect(parede):
                if movimento_x > 0:
                    self.rect.right = parede.left
                elif movimento_x < 0:
                    self.rect.left = parede.right

        self.rect.y += movimento_y

        for parede in paredes:
            if self.rect.colliderect(parede):
                if movimento_y > 0:
                    self.rect.bottom = parede.top
                elif movimento_y < 0:
                    self.rect.top = parede.bottom

        self.rect.clamp_ip(tela.get_rect())

    def atualizar(self, personagem, paredes, mapa, meio_mapa, tela):
        agora = pygame.time.get_ticks()
        visivel = self.jogador_visivel(personagem, paredes)

        # Estado 1: patrulhando
        if self.estado == "patrulhando":
            if visivel:
                self.mudar_estado("alerta")
                self.inicio_alerta = agora
                self.ultimo_local_jogador = personagem.rect.center
            else:
                self.patrulhar()

        # Estado 2: alerta
        elif self.estado == "alerta":
            if visivel:
                self.ultimo_local_jogador = personagem.rect.center

                if agora - self.inicio_alerta >= self.tempo_alerta:
                    self.mudar_estado("perseguindo")
                    self.inicio_busca = 0
                    self.ultima_busca = 0
            else:
                # Se perder o jogador durante o alerta, volta à patrulha
                self.mudar_estado("patrulhando")

        # Estado 3: perseguindo
        elif self.estado == "perseguindo":
            if visivel:
                self.ultimo_local_jogador = personagem.rect.center
                self.inicio_busca = 0
            else:
                if self.inicio_busca == 0:
                    self.inicio_busca = agora
                # Desiste depois de procurar por um tempo
                if agora - self.inicio_busca >= self.tempo_busca:
                    self.mudar_estado("patrulhando")
                    self.caminho = []
                    self.inicio_busca = 0
                    return
            # Atualiza o caminho periodicamente
            if agora - self.ultima_busca >= self.intervalo_busca:
                if self.ultimo_local_jogador is not None:
                    self.buscar_caminho(
                        self.ultimo_local_jogador,
                        mapa,
                        meio_mapa
                    )

                self.ultima_busca = agora
            self.mover_perseguindo(paredes, tela)

    def DesenharNaTela(self, tela):
        tela.blit(self.imagem, self.rect)
