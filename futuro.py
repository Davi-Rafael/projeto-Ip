from Constantes import cores
import math
import random
import pygame

MUNDO_L, MUNDO_A = 1900, 1200   # arena maior que a janela: a câmera segue o jogador
ACERTOS = 5                     # vezes que é preciso devolver o tiro ao boss
VIDA = 3
VEL_TIRO = 10                   # px por quadro do tiro devolvido (homing)


class Futuro:
    """Fase bullet hell: o boss se move atirando; de vez em quando solta um orbe ciano.
    Pegue o orbe e aperte E / ESPAÇO para lançá-lo de volta (ele persegue o boss)."""

    def __init__(self, largura_janela, altura_janela):
        self.janela = pygame.Rect(0, 0, largura_janela, altura_janela)
        self.mundo = pygame.Rect(0, 0, MUNDO_L, MUNDO_A)
        self.fonte = pygame.font.SysFont("arial", 22, bold = True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold = True)
        self.jogador = None
        self.concluido = False
        self._zerar()

    def _zerar(self):
        self.t = 0                       # quadros
        self.vida = VIDA
        self.invul = 0
        self.boss = [MUNDO_L / 2, 240.0]
        self.balas, self.orbes, self.tiros = [], [], []   # [x, y, vx, vy] (tiros: [x, y])
        self.segurando = False
        self.acertos = 0
        self.recarga = 90
        self.recarga_orbe = 150
        self.n_ataque = 0
        self.flash = 0
        self.espera = 0
        self.estado = "jogando"          # "jogando", "morto" ou "venceu"

    def entrar(self, personagem):
        self.jogador = personagem
        self.concluido = False
        self.reiniciar()

    def reiniciar(self):
        self._zerar()
        self.jogador.rect.center = (MUNDO_L // 2, MUNDO_A - 160)

    # ataques
    def bala(self, x, y, ang, v):
        self.balas.append([x, y, math.cos(ang) * v, math.sin(ang) * v])

    def atacar(self, px, py):
        nivel = self.acertos                       # quanto mais acertos, mais difícil
        self.recarga = max(28, 80 - 12 * nivel)
        self.n_ataque += 1
        bx, by = self.boss
        m = self.n_ataque % 3
        if m == 0:                                  # anel
            n = 12 + 2 * nivel
            for i in range(n):
                self.bala(bx, by, self.t / 60 + i * 2 * math.pi / n, 2.8)
        elif m == 1:                                # leque mirado no jogador
            a0 = math.atan2(py - by, px - bx)
            for i in range(-1 - nivel // 2, 2 + nivel // 2):
                self.bala(bx, by, a0 + i * 0.16, 4.2)
        else:                                       # espiral
            for i in range(8):
                self.bala(bx, by, self.t / 30 + i * 0.6, 3.4)

    def soltar_orbe(self, px, py):
        bx, by = self.boss
        a = math.atan2(py - by, px - bx) + random.uniform(-0.5, 0.5)
        self.orbes.append([bx, by, math.cos(a) * 2.4, math.sin(a) * 2.4])
        self.recarga_orbe = 210

    def machucar(self, px, py):
        self.vida -= 1
        self.invul = 80
        self.balas = [b for b in self.balas if (b[0] - px) ** 2 + (b[1] - py) ** 2 > 130 ** 2]
        if self.vida <= 0:
            self.estado = "morto"

    def lancar(self):
        """Tecla E / ESPAÇO: lança o orbe (se estiver segurando) ou tenta de novo (se morreu)."""
        if self.jogador is None:
            return
        if self.estado == "morto":
            self.reiniciar()
        elif self.estado == "jogando" and self.segurando:
            self.segurando = False
            self.tiros.append([float(self.jogador.rect.centerx), float(self.jogador.rect.centery)])

    # lógica
    def atualizar(self, personagem, mover, dx, dy):
        self.jogador = personagem
        self.flash = max(0, self.flash - 1)
        if self.estado == "venceu":
            self.espera -= 1
            if self.espera <= 0:
                self.concluido = True
            return
        if self.estado != "jogando":
            return
        self.t += 1
        self.invul = max(0, self.invul - 1)
        mover(personagem.rect, dx, dy, [], self.mundo)
        px, py = personagem.rect.center

        seg = self.t / 60                           # o boss anda de um lado pro outro atirando
        self.boss = [MUNDO_L / 2 + math.sin(seg * 0.5) * 500, 240 + math.sin(seg * 1.3) * 50]
        self.recarga -= 1
        if self.recarga <= 0:
            self.atacar(px, py)
        self.recarga_orbe -= 1
        if self.recarga_orbe <= 0 and len(self.orbes) + int(self.segurando) < 2:
            self.soltar_orbe(px, py)

        for lista in (self.balas, self.orbes):
            for b in lista:
                b[0] += b[2]
                b[1] += b[3]
        self.balas = [b for b in self.balas if -60 < b[0] < MUNDO_L + 60 and -60 < b[1] < MUNDO_A + 60]
        self.orbes = [o for o in self.orbes if -60 < o[0] < MUNDO_L + 60 and -60 < o[1] < MUNDO_A + 60]

        if self.invul == 0 and any((b[0] - px) ** 2 + (b[1] - py) ** 2 < 17 ** 2 for b in self.balas):
            self.machucar(px, py)
        for o in list(self.orbes):
            if not self.segurando and (o[0] - px) ** 2 + (o[1] - py) ** 2 < 30 ** 2:
                self.orbes.remove(o)
                self.segurando = True
        for q in list(self.tiros):                  # tiro homing: sempre vira na direção do boss
            a = math.atan2(self.boss[1] - q[1], self.boss[0] - q[0])
            q[0] += math.cos(a) * VEL_TIRO
            q[1] += math.sin(a) * VEL_TIRO
            if math.hypot(self.boss[0] - q[0], self.boss[1] - q[1]) < 55:
                self.tiros.remove(q)
                self.acertos += 1
                self.flash = 15
                if self.acertos >= ACERTOS:
                    self.estado = "venceu"
                    self.espera = 90
                    self.balas = []

    # desenho
    def camera(self, personagem):
        x = personagem.rect.centerx - self.janela.w // 2
        y = personagem.rect.centery - self.janela.h // 2
        return max(0, min(x, self.mundo.w - self.janela.w)), max(0, min(y, self.mundo.h - self.janela.h))

    def _texto(self, tela, txt, fonte, cor, centro):
        img = fonte.render(txt, True, cor)
        tela.blit(img, img.get_rect(center = centro))

    def desenhar(self, tela, personagem, gemas):
        cx, cy = self.camera(personagem)
        w, h = self.janela.w, self.janela.h
        tela.fill(cores["Fundo Futuro"])
        for gx in range(0, MUNDO_L + 1, 100):
            if 0 <= gx - cx <= w:
                pygame.draw.line(tela, cores["Grade Futuro"], (gx - cx, 0), (gx - cx, h))
        for gy in range(0, MUNDO_A + 1, 100):
            if 0 <= gy - cy <= h:
                pygame.draw.line(tela, cores["Grade Futuro"], (0, gy - cy), (w, gy - cy))
        pygame.draw.rect(tela, cores["Borda Futuro"], (-cx, -cy, MUNDO_L, MUNDO_A), 4)
        for g in gemas:
            g.desenhar_camera(tela, cx, cy, self.t / 60)
        for o in self.orbes:
            p = (int(o[0] - cx), int(o[1] - cy))
            pygame.draw.circle(tela, cores["Orbe Futuro"], p, 14)
            pygame.draw.circle(tela, cores["Branco"], p, 14 + int(3 * math.sin(self.t / 8)), 2)
        for b in self.balas:
            p = (int(b[0] - cx), int(b[1] - cy))
            pygame.draw.circle(tela, cores["Bala Futuro"], p, 7)
            pygame.draw.circle(tela, cores["Branco"], p, 3)
        for q in self.tiros:
            pygame.draw.circle(tela, cores["Amarelo Vitória"], (int(q[0] - cx), int(q[1] - cy)), 10)
        bx, by = int(self.boss[0] - cx), int(self.boss[1] - cy)
        cor = cores["Branco"] if self.flash > 0 else cores["Chefe Futuro"]
        for i in range(3):
            a = self.t / 60 * (1 + i * 0.5) + i * 2
            pygame.draw.circle(tela, cor, (bx + int(math.cos(a) * 62), by + int(math.sin(a) * 62)), 8)
        pygame.draw.circle(tela, cores["Núcleo Futuro"], (bx, by), 46)
        pygame.draw.circle(tela, cor, (bx, by), 46, 4)
        pygame.draw.circle(tela, cores["Ciano"], (bx, by), 12)

        r = personagem.rect
        if self.estado != "morto" and (self.invul == 0 or (self.invul // 4) % 2):
            tela.blit(personagem.imagem, (r.x - cx, r.y - cy))
            pygame.draw.circle(tela, cores["Branco"], (r.centerx - cx, r.centery - cy), 4)   # hitbox
        if self.segurando:
            pygame.draw.circle(tela, cores["Orbe Futuro"], (r.centerx - cx, r.top - cy - 12), 8)

        # hud
        for i in range(VIDA):
            pygame.draw.circle(tela, cores["Vida Jogador"], (w - 30 - i * 26, 28), 9, 0 if i < self.vida else 2)
        pygame.draw.rect(tela, cores["Barra Futuro Vazia"], (w // 2 - 160, 14, 320, 16))
        pygame.draw.rect(tela, cores["Barra Futuro Cheia"], (w // 2 - 160, 14, int(320 * self.acertos / ACERTOS), 16))
        self._texto(tela, f"SUPER IA - acertos {self.acertos}/{ACERTOS}", self.fonte_pequena, cores["Branco"], (w // 2, 46))
        if self.segurando:
            self._texto(tela, "Orbe pronto! [E] ou [ESPAÇO] para lançar", self.fonte_pequena, cores["Ciano Cristal"], (w // 2, h - 30))
        elif self.estado == "jogando" and self.t < 300:
            self._texto(tela, "Desvie das balas e pegue os orbes ciano que o boss solta", self.fonte_pequena, cores["Texto Futuro"], (w // 2, h - 30))
        if self.estado == "morto":
            pygame.draw.rect(tela, cores["Fundo Painel"], (w // 2 - 230, h // 2 - 50, 460, 100))
            pygame.draw.rect(tela, cores["Borda Dourada"], (w // 2 - 230, h // 2 - 50, 460, 100), 3)
            self._texto(tela, "Você foi apagado...", self.fonte, cores["Texto Derrota"], (w // 2, h // 2 - 14))
            self._texto(tela, "[E] tentar de novo", self.fonte_pequena, cores["Branco"], (w // 2, h // 2 + 24))
        if self.estado == "venceu":
            self._texto(tela, "FENDA FECHADA!", self.fonte, cores["Amarelo Vitória"], (w // 2, h // 2))
