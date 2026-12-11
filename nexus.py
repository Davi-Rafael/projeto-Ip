from Constantes import cores
from array import array
import math
import random
import pygame
# o ataque de memória usa quatro pisos, cada um com uma nota diferente
class MemoriaPisos:
    ESPERA = 30  # meio segundo a 60 fps
    CORES = [cores["Piso Memória Vermelho"], cores["Piso Memória Azul"], cores["Piso Memória Verde"], cores["Piso Memória Amarelo"]]

    def __init__(self, mundo, tamanho):
        # começa com pisos diferentes e evita repetir o mesmo piso seguido
        self.seq = random.sample(range(4), min(4, tamanho))
        while len(self.seq) < tamanho:
            self.seq.append(random.choice([n for n in range(4) if n != self.seq[-1]]))

        # os pisos ficam espalhados pela arena para o jogador precisar andar
        self.pisos = [pygame.Rect(0, 0, 100, 100) for _ in range(4)]
        for r, (x, y) in zip(self.pisos, [(.25, .30), (.75, .30), (.25, .70), (.75, .70)]):
            r.center = (int(mundo.w*x), int(mundo.h*y))

        # guarda o progresso da resposta e o último piso em que o jogador pisou
        self.quadro = 0
        self.i = 0
        self.resultado = None
        self.anterior = None

        # dá mais tempo para responder quando a sequência fica maior
        self.duracao = 60* (12+5*tamanho)
        self.fim_exibicao = self.ESPERA+len(self.seq)*60
        self.sons = []

        # gera as notas usando o formato de áudio que o pygame já está usando
        formato = pygame.mixer.get_init()
        if formato and formato[1] == -16:
            taxa, _, canais = formato
            for freq in (330, 440, 550, 660):
                dados = array('h')
                total = int(taxa*.28)
                for i in range(total):
                    # suaviza o começo e o fim da nota para evitar estalos
                    envelope = min(1, i/200, (total-i)/200)
                    v = int(6500*math.sin(2*math.pi*freq*i/taxa)*envelope)
                    dados.extend([v]*canais)
                self.sons.append(pygame.mixer.Sound(buffer = dados.tobytes()))
        self.fonte = pygame.font.SysFont('arial', 24, bold = True)

    # só toca a nota se o áudio tiver sido inicializado
    def tocar(self, i):
        if self.sons:
            self.sons[i].play()

    def atualizar(self, p):
        self.quadro += 1

        # descobre qual piso está embaixo do centro do personagem
        atual = next((i for i, r in enumerate(self.pisos) if r.collidepoint(p.rect.center)), None)

        # primeiro mostra a sequência, sem contar os passos do jogador
        if self.quadro <= self.fim_exibicao:
            # desconta o meio segundo de espera antes da primeira nota
            passo = self.quadro-self.ESPERA-1
            if passo >= 0 and passo%60 == 0:
                self.tocar(self.seq[passo//60])
            self.anterior = atual
            return

        # se o tempo acabar, o jogador falha no desafio
        if self.quadro > self.fim_exibicao+self.duracao:
            self.resultado = False
            return

        # só registra uma nova entrada no piso, não cada quadro em cima dele
        if atual is not None and atual != self.anterior:
            self.tocar(atual)
            if atual != self.seq[self.i]:
                self.resultado = False
            else:
                self.i += 1
                if self.i == len(self.seq):
                    self.resultado = True
        self.anterior = atual

    def desenhar(self, tela):
        # durante a demonstração, só o piso da nota atual fica aceso
        vendo = self.quadro <= self.fim_exibicao
        passo = self.quadro-self.ESPERA-1
        luz = self.seq[passo//60] if vendo and passo >= 0 and passo%60 < 40 else -1
        for i, r in enumerate(self.pisos):
            cor = self.CORES[i]
            pygame.draw.rect(tela, cor if i == luz or not vendo else tuple(c//4 for c in cor), r, border_radius = 8)
            pygame.draw.rect(tela, cores["Branco"] if i == luz else cor, r, 4, border_radius = 8)
            img = self.fonte.render(str(i+1), True, cores["Branco"])
            tela.blit(img, img.get_rect(center = r.center))
        w, h = tela.get_size()
        msg = 'Observe a sequência dos pisos!' if vendo else f'Pise na ordem certa: {self.i}/{len(self.seq)} | {max(0, (self.duracao+self.fim_exibicao-self.quadro+59)//60)} s'
        img = self.fonte.render(msg, True, cores["Branco"])
        tela.blit(img, img.get_rect(center = (w//2, 75)))


# a última fase junta os tiros, os feixes e a memória em uma luta só
class Nexus:
    def __init__(self, w, h, sprites):
        self.mundo = pygame.Rect(0, 0, w, h)
        self.sprites = sprites
        self.fonte = pygame.font.SysFont('arial', 24, bold = True)
        self.memoria = None
        self.vida = 5
        self.concluido = False

    # reinicia a luta e coloca o jogador longe do chefe
    def entrar(self, p):
        self.vida = 5
        self.hp = 15
        self.t = 0
        self.inv = 0
        self.balas = []
        self.dinos = []
        self.feixes = []
        self.memoria = None
        self.concluido = False
        self.boss = pygame.Vector2(self.mundo.centerx, 150)
        p.rect.center = (self.mundo.centerx, self.mundo.bottom-80)

    def tecla(self, k, p):
        # durante a memória, o combate fica pausado mas o jogador ainda pode andar
        if self.memoria:
            return
        elif self.vida <= 0 and k in (pygame.K_RETURN, pygame.K_e, pygame.K_SPACE):
            self.entrar(p)

    # a invulnerabilidade evita perder várias vidas de uma vez, exceto no erro de memória
    def dano(self, forcado = False):
        # faz o personagem piscar enquanto estiver invulnerável
        if self.vida > 0 and (forcado or not self.inv):
            self.vida -= 1
            self.inv = 80

    # recebe a colisão dos orbes da arma que já existe no main
    def acertar(self, r):
        if self.vida <= 0 or self.concluido or self.memoria:
            return True

        # cada orbe que acerta o chefe tira um ponto de vida
        if self.boss.distance_to(r.center) < 45:
            self.hp -= 1
            if self.hp <= 0:
                self.concluido = True
            return True

        # os dinossauros seguem o jogador até o tempo deles acabar
        for d in self.dinos[:]:
            if d[0].distance_to(r.center) < 25:
                self.dinos.remove(d)
                return True
        return False

    def atualizar(self, p, mover, dx, dy):
        if self.vida <= 0 or self.concluido:
            return
        if self.memoria:
            mover(p.rect, dx, dy, [], self.mundo)
            self.memoria.atualizar(p)
            if self.memoria.resultado is not None:
                if not self.memoria.resultado:
                    self.dano(True)
                self.memoria = None
            return

        # o relógio do combate só avança fora do desafio de memória
        self.t += 1
        self.inv = max(0, self.inv-1)
        mover(p.rect, dx, dy, [], self.mundo)

        # faz o chefe oscilar de um lado para o outro
        self.boss.x = self.mundo.centerx+math.sin(self.t/100)*self.mundo.w*.25
        alvo = pygame.Vector2(p.rect.center)

        # dispara um leque de cinco balas na direção do jogador
        if self.t%65 == 0:
            a = math.atan2(alvo.y-self.boss.y, alvo.x-self.boss.x)
            for i in range(-2, 3):
                self.balas.append([self.boss.copy(), pygame.Vector2(math.cos(a+i*.20), math.sin(a+i*.20))*4])

        # traz dois dinossauros por alguns segundos
        if self.t%420 == 0:
            self.dinos.extend([[pygame.Vector2(x, self.mundo.centery), 300] for x in (30, self.mundo.right-30)])

        # limpa os ataques antes de mostrar os pisos e aumenta a dificuldade aos poucos
        if self.t%540 == 0:
            self.balas.clear()
            self.feixes.clear()
            self.memoria = MemoriaPisos(self.mundo, min(6, 3+self.t//1080))
            return

        # cria um feixe que avisa antes de começar a causar dano
        if self.t%240 == 0:
            self.feixes.append([self.boss.copy(), math.atan2(alvo.y-self.boss.y, alvo.x-self.boss.x), 0])

        # move as balas e remove as que acertaram ou saíram da arena
        for b in self.balas[:]:
            b[0] += b[1]
            if not self.mundo.inflate(40, 40).collidepoint(b[0]):
                self.balas.remove(b)
            elif b[0].distance_to(alvo) < 18:
                self.dano()
                self.balas.remove(b)
        for d in self.dinos[:]:
            v = alvo-d[0]
            if v.length() > 1:
                d[0] += v.normalize()*2.3
            d[1] -= 1
            if d[0].distance_to(alvo) < 24:
                self.dano()
            if d[1] <= 0:
                self.dinos.remove(d)

        # o feixe só machuca depois do aviso e desaparece logo depois
        for f in self.feixes[:]:
            f[2] += 1
            f[1] += .005
            if 75 <= f[2] < 135:
                v = alvo-f[0]
                u = pygame.Vector2(math.cos(f[1]), math.sin(f[1]))
                if v.dot(u) > 0 and abs(v.cross(u)) < 18:
                    self.dano()
            if f[2] >= 135:
                self.feixes.remove(f)

    def desenhar(self, tela, p):
        # desenha o fundo escuro e as formas geométricas da arena
        tela.fill(cores["Fundo Nexus"])
        c = self.mundo.center
        for i in range(1, 9):
            n = 3+i%4
            pts = [(c[0]+math.cos(self.t*.003+k*math.tau/n)*i*100, c[1]+math.sin(self.t*.003+k*math.tau/n)*i*100) for k in range(n)]
            pygame.draw.polygon(tela, cores["Geometria Nexus"], pts, 1)
        for f in self.feixes:
            fim = f[0]+pygame.Vector2(math.cos(f[1]), math.sin(f[1]))*2000
            pygame.draw.line(tela, cores["Feixe Nexus Ativo"] if f[2] >= 75 else cores["Aviso Feixe Nexus"], f[0], fim, 20 if f[2] >= 75 else 2)
        for b in self.balas:
            pygame.draw.circle(tela, cores["Bala Nexus"], b[0], 7)
        for d in self.dinos:
            img = self.sprites[(self.t//7)%len(self.sprites)]
            tela.blit(img, img.get_rect(center = d[0]))

        # os três triângulos girando formam o visual do chefe
        for i in range(3):
            pts = [self.boss+pygame.Vector2(math.cos(self.t*.025*(i+1)+k*math.tau/3), math.sin(self.t*.025*(i+1)+k*math.tau/3))*(45-i*10) for k in range(3)]
            pygame.draw.polygon(tela, (cores["Chefe Nexus Rosa"], cores["Chefe Nexus Ciano"], cores["Chefe Nexus Dourado"])[i], pts, 3)
        if self.memoria:
            self.memoria.desenhar(tela)
        if self.vida > 0 and (self.memoria or not self.inv or self.t//6%2):
            tela.blit(p.imagem, p.rect)

        # mostra a vida do chefe e os indicadores da luta
        w, h = tela.get_size()
        pygame.draw.rect(tela, cores["Barra Nexus Vazia"], (w//2-160, 15, 320, 16))
        pygame.draw.rect(tela, cores["Barra Nexus Cheia"], (w//2-160, 15, max(0, 320*self.hp//15), 16))
        nome = self.fonte.render("???", True, cores["Branco"])
        tela.blit(nome, nome.get_rect(center = (w//2, 48)))
        for i in range(5):
            pygame.draw.circle(tela, cores["Vida Jogador"], (w-35-i*28, 25), 10, 0 if i < self.vida else 2)
        msg = '??? — F: atirar | CTRL: concentração' if self.vida > 0 else 'Você foi apagado... [Enter] tentar novamente'
        img = self.fonte.render(msg, True, cores["Branco"])
        tela.blit(img, img.get_rect(center = (w//2, h-30)))
