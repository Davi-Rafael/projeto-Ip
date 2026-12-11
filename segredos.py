from Constantes import cores
import os
import shutil
import subprocess
import tempfile
import time
import math
import pygame
from castelo import quebrar_texto

try:
    import cv2   # opcional: só para o vídeo do bad apple (pip install opencv-python)
except ImportError:
    cv2 = None

PASTA = os.path.dirname(os.path.abspath(__file__))


def achar(nomes):
    for pasta in (PASTA, os.path.join(PASTA, "videos"), os.path.join(PASTA, "imagens"), os.path.join(PASTA, "sounds")):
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
        # procura um áudio separado antes de tentar extrair o som do vídeo
        self.audio_temp = None
        audio = achar(["bad_apple.ogg", "bad_apple.mp3", "bad_apple.wav", "bad_apple.wave", "Bad Apple.mp3"])
        # se só tiver o vídeo, tenta usar o ffmpeg para separar o áudio
        if not audio and video:
            ffmpeg = shutil.which("ffmpeg")
            if ffmpeg:
                fd, self.audio_temp = tempfile.mkstemp(suffix = ".wav")
                os.close(fd)
                try:
                    subprocess.run([ffmpeg, "-y", "-i", video, "-vn", "-acodec", "pcm_s16le", self.audio_temp], check = True, stdout = subprocess.DEVNULL, stderr = subprocess.DEVNULL, timeout = 60)
                    audio = self.audio_temp
                except (OSError, subprocess.SubprocessError):
                    print("Bad Apple: não foi possível extrair o áudio do vídeo.")
            else:
                print("Bad Apple: coloque bad_apple.mp3 na pasta sounds ou instale FFmpeg.")
        # a música começa junto com o vídeo
        if audio:
            try:
                pygame.mixer.music.load(audio)
                pygame.mixer.music.set_volume(0.5)
                pygame.mixer.music.play(-1)
                self.t0 = time.time()
            except Exception as erro:
                print("Bad Apple: erro de áudio:", erro)

    def parar(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        # apaga o arquivo temporário quando o jogador sai da sala
        if self.audio_temp:
            try:
                pygame.mixer.music.unload()
                os.remove(self.audio_temp)
            except OSError:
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
        tela.fill(cores["Branco"])   # placeholder:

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
        self.fonte = pygame.font.SysFont("arial", 22, bold = True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold = True)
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
            tela.fill(cores["Fundo Relojoeiro"])
            for x in range(0, self.janela.w, 80):
                pygame.draw.line(tela, cores["Grade Relojoeiro"], (x, 0), (x, self.janela.h))
        c = self.npc.center
        if self.tipo == "moxxie":
            if self.foto:
                tela.blit(self.foto, self.foto.get_rect(center = c))
        else:
            pygame.draw.circle(tela, cores["Relógio Dourado"], c, 30)
            pygame.draw.circle(tela, cores["Ponteiros Relógio"], c, 30, 3)
            pygame.draw.line(tela, cores["Ponteiros Relógio"], c, (c[0], c[1] - 20), 3)
            pygame.draw.line(tela, cores["Ponteiros Relógio"], c, (c[0] + 14, c[1] + 6), 3)
        pygame.draw.rect(tela, cores["Saída Secreta"], self.saida)
        img = self.fonte_pequena.render("SAÍDA", True, cores["Texto Saída"])
        tela.blit(img, img.get_rect(center = self.saida.center))
        tela.blit(personagem.imagem, personagem.rect)
        if self.dialogo:
            caixa = pygame.Rect(30, self.janela.h - 150, self.janela.w - 60, 110)
            pygame.draw.rect(tela, cores["Fundo Painel"], caixa)
            pygame.draw.rect(tela, cores["Borda Dourada"], caixa, 3)
            tela.blit(self.fonte.render(self.nome, True, cores["Dourado Diálogo"]), (caixa.x + 20, caixa.y + 12))
            y = caixa.y + 44
            for linha in quebrar_texto(self.dialogo[self.dialogo_i], self.fonte, caixa.w - 40)[:2]:
                tela.blit(self.fonte.render(linha, True, cores["Branco"]), (caixa.x + 20, y))
                y += 28
        elif personagem.rect.inflate(50, 50).colliderect(self.npc):
            dica = self.fonte_pequena.render("[E] Falar", True, cores["Branco"])
            tela.blit(dica, dica.get_rect(center = (self.janela.w // 2, self.npc.bottom + 30)))

# os nomes também são os nomes dos arquivos png, sem a extensão
UMAS = '''Super Creek|Grass Wonder|Sirius Symboli|Bamboo Memory|Sakura Laurel|Rulership|Tosen Jordan|Twin Turbo|Logotype|Espoir City|Special Week|Katsuragi Ace|Fusaichi Pandora|Mejiro Dober|Sakura Chitose O|Tsurumaru Tsuyoshi|Narita Top Road|Forever Young|Ikuno Dictus|Fuji Kiseki|Matikanetannhauser|Mejiro Ardan|Air Messiah|Win Marilyn|Seeking the Pearl|Vivlos|Hishi Miracle|Gold City|Kawakami Princess|Smart Falcon|Curren Chan|Mihono Bourbon|Royce and Royce|Epiphaneia|Sounds of Earth|Yaeno Muteki|Victoire Pisa|El Condor Pasa|Kitasan Black|Mr. C.B.|Zenno Rob Roy|Kiseki|Mejiro Ryan|Sakura Chiyono O|Nakayama Festa|Agnes Digital|Air Groove|King Halo|Narita Taishin|Gold Ship|Mejiro McQueen|Loves Only You|T.M. Opera O|Daiwa Scarlet|Duramente|Orfevre|Air Shakur|Inari One|Cesario|Daring Tact|Marvelous Sunday|Dream Journey|Mejiro Palmer|Fenomeno|Curren Bouquetd'or|Gentildonna|Efforia|Shinko Windy|K.S.Miracle|Jungle Pocket|Tamamo Cross|Yukino Bijin|Meisho Doto|Buena Vista|Winning Ticket|Admire Vega|Sakura Bakushin O|Win Variation|Tanino Gimlet|Symboli Rudolf|Lucky Lilac|Almond Eye|Nice Nature|Daiichi Ruby|Satono Crown|Yamanin Zephyr|Chrono Genesis|Agnes Tachyon|Admire Groove|Matikanefukukita|Satono Diamond|Daring Heart|Vodka|Eishin Flash|Biko Pegasus|Neo Universe|Tokai Teio|Rose Kingdom|Gran Alegria|Sweep Tosho|Oguri Cap|Still in Love|Silence Suzuka|Aston Machan|Blast Onepiece|Hokko Tarumae|Mejiro Ramonu|Mayano Top Gun|Samson Big|North Flight|Verxina|Genuine|Hishi Amazon|Seiun Sky|Wonder Acute|Rice Shower|Cheval Grand|Marche Lorraine|Nishino Flower|Hishi Akebono|Transcend|Rhein Kraft|Mejiro Bright|Stay Gold|Haru Urara|Biwa Hayahide|Fine Motion|Copano Rickey|Phalaenopsis|Titleholder|Calstone Light O|Believe|Taiki Shuttle|Furioso|Narita Brian|Maruzensky|Durandal|Red Desire|Tap Dance City|Dantsu Flame|Bubble Gum Fellow|Manhattan Cafe|No Reason|Daitaku Helios|Symboli Kris S|Ines Fujin'''.split('|')


def desenhar_entrada(tela, rect, tipo):
    if tipo == 'porta':
        pygame.draw.rect(tela, cores['Fundo Painel'], rect)
        pygame.draw.rect(tela, cores['Dourado'], rect, 3)
        pygame.draw.circle(tela, cores['Dourado'], (rect.right - 9, rect.centery), 3)
    elif tipo == 'falha':
        pygame.draw.lines(tela, cores['Ciano'], False, [rect.topleft, rect.center, rect.topright, rect.midbottom], 4)
    else:
        for i in range(3):
            pygame.draw.ellipse(tela, cores['Violeta'], rect.inflate(-i * 10, -i * 10), 2)


class SalaPosJogo:
    def __init__(self, largura, altura, tipo):
        self.tipo = tipo
        self.largura_visivel = largura
        self.janela = pygame.Rect(0, 0, largura, altura)
        self.fonte = pygame.font.SysFont('arial', 22)
        self.dialogo = None
        self.saiu = False
        self.npcs = []
        self.fundo_corredor = None
        if tipo == 'uma':
            # repete o fundo junto com a câmera, sem criar uma imagem enorme
            caminho_fundo = achar(['last_corridor.png'])
            if caminho_fundo:
                try:
                    fundo = pygame.image.load(caminho_fundo).convert_alpha()
                    altura_parede = max(80, altura // 2 - 160)
                    largura_fundo = max(120, round(fundo.get_width() * altura_parede / 140))
                    parede = pygame.transform.scale(fundo.subsurface((0, 0, 120, 140)), (largura_fundo, altura_parede))
                    piso = pygame.transform.scale(fundo.subsurface((0, 140, 120, 58)), (largura_fundo, altura - altura_parede))
                    self.fundo_corredor = pygame.Surface((largura_fundo, altura))
                    self.fundo_corredor.blit(parede, (0, 0))
                    self.fundo_corredor.blit(piso, (0, altura_parede))
                except (OSError, pygame.error):
                    pass

            # aumenta os retratos sem fechar a passagem no meio do corredor
            tamanho_uma = min(210, (altura - 160) // 2)
            passo_uma = tamanho_uma + 55
            self.janela.w = max(largura, ((len(UMAS) + 1) // 2) * passo_uma + 220)
            for i, nome in enumerate(UMAS):
                y = altura // 2 - 60 - tamanho_uma if i % 2 == 0 else altura // 2 + 60
                rect = pygame.Rect(100 + (i // 2) * passo_uma, y, tamanho_uma, tamanho_uma)
                caminho = achar([nome + '.png'])
                if not caminho:
                    caminho = next((str(p) for p in __import__('pathlib').Path(PASTA, 'imagens').rglob(nome + '.png')), None)
                foto = None
                if caminho:
                    try:
                        img = pygame.image.load(caminho).convert_alpha()
                        escala = min(tamanho_uma / img.get_width(), tamanho_uma / img.get_height())
                        foto = pygame.transform.smoothscale(img, (max(1, int(img.get_width()*escala)), max(1, int(img.get_height()*escala))))
                    except pygame.error:
                        pass
                self.npcs.append((nome, rect, foto))
        else:
            nome = 'Old Man Consequences' if tipo == 'oldman' else '???'
            rect = pygame.Rect(0, 0, 90, 90)
            rect.center = self.janela.center
            if tipo == 'oldman':
                # só o corpo bloqueia a passagem, a vara fica por cima do lago
                limite = min(altura * 0.85, largura * 0.65, (largura * 0.30 + 175) / 0.80)
                rect.center = (int(largura // 2 + 100 + largura // 6 - limite * 0.80),
                               int(altura // 2 + 55 - limite * 392 / 637 * 0.27))
            # o pescador precisa de uma imagem maior por causa da vara
            nomes = ["old_man_consequences.png", "Old Man Consequences.png", "oldman.png"] if tipo == "oldman" else ["bug.png"]
            caminho = achar(nomes)
            foto = None
            if caminho:
                try:
                    img = pygame.image.load(caminho).convert_alpha()
                    limite = min(altura * 0.85, largura * 0.65, (largura * 0.30 + 175) / 0.80) if tipo == 'oldman' else 90
                    escala = min(limite / img.get_width(), limite / img.get_height())
                    foto = pygame.transform.scale(img, (max(1, int(img.get_width() * escala)), max(1, int(img.get_height() * escala))))
                except (OSError, pygame.error):
                    pass
            self.npcs.append((nome, rect, foto))
        self.npc = self.npcs[0][1]
        self.obstaculos = [r for _, r, _ in self.npcs]
        self.saida = pygame.Rect(0, altura // 2 - 45, 30, 90)

    def entrar(self, personagem):
        personagem.rect.center = (65, self.janela.centery)

    def parar(self):
        pass

    def camera(self, personagem):
        largura = self.largura_visivel
        return max(0, min(self.janela.w - largura, personagem.rect.centerx - largura // 2)), 0

    def atualizar(self, personagem, mover, dx, dy):
        if not self.dialogo:
            mover(personagem.rect, dx, dy, self.obstaculos, self.janela)
            self.saiu = self.saida.colliderect(personagem.rect)

    def interagir(self, personagem):
        if self.dialogo:
            self.dialogo = None
            return
        perto = [(n, r) for n, r, _ in self.npcs if r.inflate(70, 70).colliderect(personagem.rect)]
        if perto:
            nome, _ = min(perto, key=lambda p: math.dist(p[1].center, personagem.rect.center))
            fala = nome
            if self.tipo == 'oldman':
                fala = 'Deixe o passado descansar. Não há mais nada para consertar aqui.'
            elif self.tipo == 'bug':
                fala = 'Eu sou um bug que nunca foi corrigido. Fiquei preso aqui, condenado a viver neste jogo para sempre.'
            self.dialogo = (nome, fala)

    def desenhar(self, tela, personagem):
        w, h = tela.get_size()
        cx, cy = self.camera(personagem)
        tela.fill(cores['Preto'] if self.tipo != 'uma' else cores['Fundo Painel'])
        if self.tipo == 'uma' and self.fundo_corredor:
            passo = self.fundo_corredor.get_width()
            for x in range(-(cx % passo), w, passo):
                tela.blit(self.fundo_corredor, (x, 0))
        if self.tipo == 'bug':
            t = pygame.time.get_ticks() // 15
            for x in range(0, w, 24):
                y = (t + x * 17) % h
                pygame.draw.line(tela, cores['Matrix Escuro'], (x, 0), (x, h))
                pygame.draw.line(tela, cores['Verde Limão'], (x, y), (x, min(h, y + 65)), 2)
        elif self.tipo == 'oldman':
            pygame.draw.ellipse(tela, cores['Lago Secreto'], (w//2 + 100, h//2 - 120, w//3, 240))
        for nome, rect, foto in self.npcs:
            r = rect.move(-cx, -cy)
            if not tela.get_rect().colliderect(r):
                continue
            if foto:
                if self.tipo == 'oldman':
                    # alinha o corpo com a colisão e deixa a ponta da vara sobre a água
                    pos = (w // 2 + 100 + w // 6 - int(foto.get_width() * 0.96),
                           h // 2 + 55 - int(foto.get_height() * 0.97))
                    tela.blit(foto, pos)
                else:
                    tela.blit(foto, foto.get_rect(center=r.center))
            else:
                cor = cores['Vermelho'] if self.tipo == 'oldman' else cores['Verde Limão'] if self.tipo == 'bug' else cores['Cinza']
                pygame.draw.rect(tela, cor, r.inflate(-25, -15), 2)
                if self.tipo == 'uma':
                    tela.blit(self.fonte.render('?', True, cor), r.center)
        pygame.draw.rect(tela, cores['Saída Secreta'], self.saida.move(-cx, -cy))
        tela.blit(personagem.imagem, personagem.rect.move(-cx, -cy))
        if self.dialogo:
            nome, fala = self.dialogo
            caixa = pygame.Rect(30, h - 140, w - 60, 110)
            pygame.draw.rect(tela, cores['Fundo Painel'], caixa)
            pygame.draw.rect(tela, cores['Borda Dourada'], caixa, 2)
            tela.blit(self.fonte.render(nome, True, cores['Dourado']), (50, h - 130))
            for i, linha in enumerate(quebrar_texto(fala, self.fonte, w - 100)):
                tela.blit(self.fonte.render(linha, True, cores['Branco']), (50, h - 95 + i * 25))
