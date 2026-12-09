import os
import time
import math
import pygame
from castelo import quebrar_texto

try:
    import cv2   # opcional: só para o vídeo do Bad Apple (pip install opencv-python)
except ImportError:
    cv2 = None

PASTA = os.path.dirname(os.path.abspath(__file__))


def achar(nomes):
    for pasta in (PASTA, os.path.join(PASTA, "videos"), os.path.join(PASTA, "imagens")):
        for nome in nomes:
            caminho = os.path.join(pasta, nome)
            if os.path.exists(caminho):
                return caminho
    return None


class BadApple:
    """Toca bad_apple.mp4 (+ bad_apple.ogg/mp3 de áudio) se existirem; senão mostra um placeholder preto e branco."""
    def __init__(self):
        self.cap, self.fps, self.i, self.quadro, self.t0 = None, 30, -1, None, time.time()
        video = achar(["bad_apple.mp4", "bad_apple.webm", "bad_apple.avi"])
        if cv2 and video:
            self.cap = cv2.VideoCapture(video)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        audio = achar(["bad_apple.ogg", "bad_apple.mp3", "bad_apple.wav"])
        if audio:
            try:
                pygame.mixer.music.load(audio)
                pygame.mixer.music.play(-1)
            except Exception:
                pass

    def parar(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        if self.cap:
            self.cap.release()

    def desenhar(self, tela):
        w, h = tela.get_size()
        el = time.time() - self.t0
        if self.cap:
            alvo, novo = int(el * self.fps), False
            while self.i < alvo:
                ok = self.cap.grab()
                self.i += 1
                novo = novo or ok
                if not ok:   # acabou: recomeça
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    self.t0, self.i, novo = time.time(), -1, False
                    break
            if novo:
                ok, f = self.cap.retrieve()
                if ok:
                    f = cv2.cvtColor(cv2.resize(f, (w, h)), cv2.COLOR_BGR2RGB)
                    self.quadro = pygame.surfarray.make_surface(f.swapaxes(0, 1))
            if self.quadro:
                tela.blit(self.quadro, (0, 0))
                return
        tela.fill((255, 255, 255))   # placeholder:

""" 

def desenhar_gato(tela, cx, cy, k=1.6):
    ""Moxxie (branco e preto) desenhado por código. Se existir imagens/moxxie.png.""
    s = lambda v: int(v * k)
    br, pr = (245, 245, 245), (25, 25, 25)
    pygame.draw.ellipse(tela, br, (cx - s(18), cy - s(2), s(36), s(24)))
    pygame.draw.ellipse(tela, pr, (cx - s(18), cy - s(2), s(36), s(24)), 2)
    pygame.draw.ellipse(tela, pr, (cx - s(4), cy + s(2), s(18), s(14)))
    pygame.draw.arc(tela, pr, (cx + s(12), cy, s(24), s(24)), 0, 2.2, 4)
    pygame.draw.polygon(tela, pr, [(cx - s(12), cy - s(14)), (cx - s(4), cy - s(16)), (cx - s(11), cy - s(28))])
    pygame.draw.polygon(tela, br, [(cx + s(12), cy - s(14)), (cx + s(4), cy - s(16)), (cx + s(11), cy - s(28))])
    pygame.draw.polygon(tela, pr, [(cx + s(12), cy - s(14)), (cx + s(4), cy - s(16)), (cx + s(11), cy - s(28))], 2)
    pygame.draw.circle(tela, br, (cx, cy - s(8)), s(13))
    pygame.draw.circle(tela, pr, (cx, cy - s(8)), s(13), 2)
    pygame.draw.circle(tela, pr, (cx - s(5), cy - s(9)), s(2))
    pygame.draw.circle(tela, pr, (cx + s(5), cy - s(9)), s(2))
    pygame.draw.circle(tela, (255, 150, 170), (cx, cy - s(4)), s(2))
 """

FALAS = {
    "moxxie": ("Moxxie", ["meow"]),
    "relogio": ("Relógio Antigo", ["Tic. Tac. Poucos encontram esta sala fora do tempo.",
                                    "Aqui o tempo anda mais devagar. Aproveite para descansar.",
                                    "Tic. Tac."]),
}


class SalaSecreta:
    """Sala de uma tela só (sem câmera). tipo: 'moxxie' (Bad Apple + gato) ou 'relogio'."""
    def __init__(self, largura, altura, tipo):
        self.janela = pygame.Rect(0, 0, largura, altura)
        self.tipo = tipo
        self.nome, self.falas = FALAS[tipo]
        self.fonte = pygame.font.SysFont("arial", 22, bold=True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold=True)
        self.saiu = False
        self.dialogo, self.dialogo_i, self.n_falas = None, 0, 0
        self.npc = pygame.Rect(0, 0, 60, 60)
        self.npc.center = (largura // 2, altura // 2 - 40)
        self.saida = pygame.Rect(largura // 2 - 50, altura - 24, 100, 24)
        self.video = BadApple() if tipo == "moxxie" else None
        self.foto = None
        caminho = achar(["moxxie.png"]) if tipo == "moxxie" else None
        if caminho:
            self.foto = pygame.transform.scale(pygame.image.load(caminho).convert_alpha(), (90, 90))

    def entrar(self, personagem):
        personagem.rect.center = (self.janela.w // 2, self.janela.h - 110)
        self.saiu = False

    def parar(self):
        if self.video:
            self.video.parar()

    def atualizar(self, personagem, mover, dx, dy):
        if self.dialogo:
            return
        mover(personagem.rect, dx, dy, [self.npc], self.janela)
        if personagem.rect.colliderect(self.saida):
            self.saiu = True

    def interagir(self, personagem):
        if self.dialogo:
            self.dialogo_i += 1
            if self.dialogo_i >= len(self.dialogo):
                self.dialogo = None
        elif personagem.rect.inflate(50, 50).colliderect(self.npc):
            self.dialogo = [self.falas[self.n_falas % len(self.falas)]] if self.tipo == "relogio" else self.falas
            self.n_falas += 1
            self.dialogo_i = 0

    def desenhar(self, tela, personagem):
        if self.video:
            self.video.desenhar(tela)
        else:
            tela.fill((40, 30, 12))
            for x in range(0, self.janela.w, 80):
                pygame.draw.line(tela, (60, 46, 20), (x, 0), (x, self.janela.h))
        c = self.npc.center
        if self.tipo == "moxxie":
            if self.foto:
                tela.blit(self.foto, self.foto.get_rect(center=c))
        else:
            pygame.draw.circle(tela, (200, 170, 60), c, 30)
            pygame.draw.circle(tela, (40, 30, 10), c, 30, 3)
            pygame.draw.line(tela, (40, 30, 10), c, (c[0], c[1] - 20), 3)
            pygame.draw.line(tela, (40, 30, 10), c, (c[0] + 14, c[1] + 6), 3)
        pygame.draw.rect(tela, (255, 120, 120), self.saida)
        img = self.fonte_pequena.render("SAÍDA", True, (30, 10, 10))
        tela.blit(img, img.get_rect(center=self.saida.center))
        tela.blit(personagem.imagem, personagem.rect)
        if self.dialogo:
            caixa = pygame.Rect(30, self.janela.h - 150, self.janela.w - 60, 110)
            pygame.draw.rect(tela, (20, 20, 28), caixa)
            pygame.draw.rect(tela, (210, 160, 0), caixa, 3)
            tela.blit(self.fonte.render(self.nome, True, (255, 205, 0)), (caixa.x + 20, caixa.y + 12))
            y = caixa.y + 44
            for linha in quebrar_texto(self.dialogo[self.dialogo_i], self.fonte, caixa.w - 40)[:2]:
                tela.blit(self.fonte.render(linha, True, (255, 255, 255)), (caixa.x + 20, y))
                y += 28
        elif personagem.rect.inflate(50, 50).colliderect(self.npc):
            dica = self.fonte_pequena.render("[E] Falar", True, (255, 255, 255))
            tela.blit(dica, dica.get_rect(center=(self.janela.w // 2, self.npc.bottom + 30)))
