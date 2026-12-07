import os
import random
import pygame
from Constantes import Tamanho, Margem, MAPA_CASTELO, NPCS_CASTELO, PAPEL_SENHA

PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde o castelo.py está

SENHA = "Vossa majestade Kamiselina em sua glória!"

# salas escondidas: (coluna inicial, coluna final, linha inicial, linha final)
SALA_QUARTO = (3, 8, 11, 15)
SALA_COZINHA = (45, 49, 20, 24)
SALA_JARDIM = (22, 32, 1, 4)

# cama do rei: canto superior esquerdo em casas (coluna, linha); ocupa 2x2 casas, no meio do quarto
CAMA = (5, 11)

NOMES_IMAGENS = [
    "parede_castelo", "chao_castelo1", "chao_castelo2", "porta_quarto", "porta_cozinha",
    "porta_saida", "porta_aberta", "portao_jardim", "grama", "tapete",
    "trono", "gaveta", "pilar", "chave", "guarda", "papel",
]


def carregar(nome, casas_largura=1, casas_altura=1):
    # casas_largura/casas_altura: quantas casas o sprite ocupa (a cama ocupa 2x2)
    img = pygame.image.load(os.path.join(PASTA, "imagens", "castelo", nome)).convert_alpha()
    return pygame.transform.scale(img, (Tamanho * casas_largura, Tamanho * casas_altura))


def carregar_castelo():
    # devolve um dicionário {nome sem .png: imagem}, assim as imagens não somem quando a função acaba
    imagens = {nome: carregar(nome + ".png") for nome in NOMES_IMAGENS}
    imagens["cama"] = carregar("cama.png", 2, 2)
    return imagens


def quebrar_texto(texto, fonte, largura):
    # o pygame não quebra linha sozinho: junta palavra por palavra até estourar a largura
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if fonte.size(teste)[0] <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


class Guarda:
    def __init__(self, nome, coluna, linha):
        self.nome = nome
        self.colocar(coluna, linha)

    def colocar(self, coluna, linha):
        self.coluna = coluna
        self.linha = linha
        lado = Tamanho - 2 * Margem  # mesma hitbox do jogador
        self.rect = pygame.Rect(coluna * Tamanho + Margem, linha * Tamanho + Margem, lado, lado)


class Castelo:
    def __init__(self, largura_janela, altura_janela):
        self.janela = pygame.Rect(0, 0, largura_janela, altura_janela)
        self.imgs = carregar_castelo()
        self.fonte = pygame.font.SysFont("arial", 22, bold=True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold=True)

        self.mundo = pygame.Rect(0, 0, len(MAPA_CASTELO[0]) * Tamanho, len(MAPA_CASTELO) * Tamanho)
        self.superficie = pygame.Surface((self.mundo.w, self.mundo.h)).convert()

        # lê o mapa: tiles sólidos, portas, objetos de interação e o ponto inicial
        self.solidos = {}   # (coluna, linha) -> Rect  (paredes e objetos fixos)
        self.objetos = {}   # letra -> Rect  (o que dá para usar com a tecla E)
        self.portas = {}    # "Q" e "S" -> Rect  (sólidas só enquanto fechadas)
        self.inicio = (1, 1)
        for lin, texto in enumerate(MAPA_CASTELO):
            for col, letra in enumerate(texto):
                rect = pygame.Rect(col * Tamanho, lin * Tamanho, Tamanho, Tamanho)
                if letra in ("#", "o", "C"):
                    self.solidos[(col, lin)] = rect
                elif letra in ("H", "T", "g"):
                    self.solidos[(col, lin)] = rect
                    self.objetos[letra] = rect
                    if letra == "T":
                        self.pos_trono = (col, lin)  # em casas (coluna, linha), sem precisar converter depois
                elif letra in ("Q", "S"):
                    self.portas[letra] = rect
                    if letra == "S":
                        self.objetos["S"] = rect
                elif letra == "P":
                    self.inicio = (col, lin)

        # a cama bloqueia as 4 casas que ocupa
        for dc in range(2):
            for dl in range(2):
                self.solidos[(CAMA[0] + dc, CAMA[1] + dl)] = pygame.Rect(
                    (CAMA[0] + dc) * Tamanho, (CAMA[1] + dl) * Tamanho, Tamanho, Tamanho)

        self.guardas = {nome: Guarda(nome, col, lin) for nome, col, lin in NPCS_CASTELO}
        self.rect_papel = pygame.Rect(PAPEL_SENHA[0] * Tamanho + 10, PAPEL_SENHA[1] * Tamanho + 10, 20, 20)

        # progresso da fase (cada passo liga o próximo)
        self.papel_caiu = False
        self.sabe_senha = False
        self.quarto_aberto = False
        self.tem_chave = False
        self.saida_aberta = False
        self.concluido = False

        # diálogo
        self.dialogo = []
        self.dialogo_i = 0
        self.ao_terminar = None
        self.rect_jogador = None

        self.renderizar()

    # ------------------------------------------------------------------ mapa
    def _piso(self, col, lin, rnd):
        c0, c1, l0, l1 = SALA_JARDIM
        if c0 <= col <= c1 and l0 <= lin <= l1:
            return self.imgs["grama"]
        col_trono, lin_trono = self.pos_trono
        if col == col_trono and lin_trono <= lin <= self.inicio[1]:
            return self.imgs["tapete"]  # tapete do trono até o spawn
        return self.imgs[rnd.choice(["chao_castelo1", "chao_castelo2"])]

    def _cobrir(self, sala):
        c0, c1, l0, l1 = sala
        area = pygame.Rect(c0 * Tamanho, l0 * Tamanho, (c1 - c0 + 1) * Tamanho, (l1 - l0 + 1) * Tamanho)
        pygame.draw.rect(self.superficie, (0, 0, 0), area)

    def renderizar(self):
        # desenha o mundo inteiro numa Surface (chamar de novo só quando uma flag mudar)
        rnd = random.Random(42)  # semente fixa: o chão sai igual toda vez
        for lin, texto in enumerate(MAPA_CASTELO):
            for col, letra in enumerate(texto):
                pos = (col * Tamanho, lin * Tamanho)
                if letra == "#":
                    self.superficie.blit(self.imgs["parede_castelo"], pos)
                elif letra == "Q":
                    self.superficie.blit(self.imgs["porta_aberta" if self.quarto_aberto else "porta_quarto"], pos)
                elif letra == "S":
                    self.superficie.blit(self.imgs["porta_aberta" if self.saida_aberta else "porta_saida"], pos)
                elif letra == "C":
                    self.superficie.blit(self.imgs["porta_cozinha"], pos)
                elif letra == "H":
                    self.superficie.blit(self.imgs["portao_jardim"], pos)
                else:
                    self.superficie.blit(self._piso(col, lin, rnd), pos)
                    if letra == "T":
                        self.superficie.blit(self.imgs["trono"], pos)
                    elif letra == "g":
                        self.superficie.blit(self.imgs["gaveta"], pos)
                    elif letra == "o":
                        self.superficie.blit(self.imgs["pilar"], pos)
        self.superficie.blit(self.imgs["cama"], (CAMA[0] * Tamanho, CAMA[1] * Tamanho))
        self._cobrir(SALA_COZINHA)
        self._cobrir(SALA_JARDIM)
        if not self.quarto_aberto:
            self._cobrir(SALA_QUARTO)

    # ------------------------------------------------------------- entrada
    def entrar(self, personagem):
        personagem.rect.topleft = (self.inicio[0] * Tamanho + Margem, self.inicio[1] * Tamanho + Margem)
        self.concluido = False
        self.dialogo = []

    # ---------------------------------------------------------- colisões
    def obstaculos(self, rect):
        # só os sólidos perto do jogador (7x7 casas), em vez do mapa inteiro
        col0, lin0 = rect.centerx // Tamanho, rect.centery // Tamanho
        lista = []
        for lin in range(lin0 - 3, lin0 + 4):
            for col in range(col0 - 3, col0 + 4):
                r = self.solidos.get((col, lin))
                if r:
                    lista.append(r)
        if not self.quarto_aberto:
            lista.append(self.portas["Q"])
        if not self.saida_aberta:
            lista.append(self.portas["S"])
        lista.extend(g.rect for g in self.guardas.values())
        return lista

    # ------------------------------------------------------------- lógica
    def atualizar(self, personagem, mover, dx, dy):
        if self.dialogo:
            return  # jogador parado enquanto fala
        mover(personagem.rect, dx, dy, self.obstaculos(personagem.rect), self.mundo)

        if self.papel_caiu and not self.sabe_senha and personagem.rect.colliderect(self.rect_papel):
            self.sabe_senha = True
            self.falar([("", "Você pegou o papel caído."), ("Papel", '"' + SENHA + '"')])

        if self.saida_aberta and self.portas["S"].collidepoint(personagem.rect.center):
            self.concluido = True

    def alvo_proximo(self, personagem):
        alcance = personagem.rect.inflate(24, 24)
        candidatos = [(nome, g.rect) for nome, g in self.guardas.items()] + list(self.objetos.items())
        melhor, menor = None, None
        for nome, rect in candidatos:
            if alcance.colliderect(rect):
                d = (rect.centerx - personagem.rect.centerx) ** 2 + (rect.centery - personagem.rect.centery) ** 2
                if menor is None or d < menor:
                    melhor, menor = nome, d
        return melhor

    def interagir(self, personagem):
        self.rect_jogador = personagem.rect
        if self.dialogo:
            self.avancar_dialogo()
            return
        alvo = self.alvo_proximo(personagem)
        if alvo is None:
            return
        if alvo in self.guardas:
            self.falar_com(alvo)
        elif alvo == "T":
            self.usar_trono()
        elif alvo == "g":
            self.usar_gaveta()
        elif alvo == "S":
            self.falar([("", "A porta de saída está trancada.")])
        elif alvo == "H":
            self.falar([("Placa", "Hortus Conclusus: o jardim murado do rei.")])

    # ------------------------------------------------------------ diálogo
    def falar(self, falas, ao_terminar=None):
        self.dialogo = falas
        self.dialogo_i = 0
        self.ao_terminar = ao_terminar

    def avancar_dialogo(self):
        self.dialogo_i += 1
        if self.dialogo_i >= len(self.dialogo):
            acao = self.ao_terminar
            self.dialogo = []
            self.ao_terminar = None
            if acao:
                acao()

    def falar_com(self, nome):
        if nome == "Guarda do jardim":
            if not self.papel_caiu:
                self.falar([(nome, "O jardim do rei é majestoso."),
                            (nome, "Não posso deixar ninguém descobrir a senha que me deram.")],
                           ao_terminar=self.soltar_papel)
            elif not self.sabe_senha:
                self.falar([(nome, "Senha? Que senha? Eu não falei nada!")])
            else:
                self.falar([(nome, "Eu não disse nada. Você não ouviu nada.")])
        elif nome == "Guarda do quarto":
            if self.quarto_aberto:
                self.falar([(nome, "Pode entrar.")])
            elif self.sabe_senha:
                self.falar([("Você", SENHA), (nome, "Entendi, pode entrar.")], ao_terminar=self.abrir_quarto)
            else:
                self.falar([(nome, "Não pode entrar!")])
        elif nome == "Guarda da cozinha":
            self.falar([(nome, "Olá."),
                        (nome, "Ouvi dizer que a chave para sair do castelo está no quarto do rei."),
                        (nome, "Mas ninguém pode entrar lá.")])
        elif nome == "Guarda da familia real":
            self.falar([(nome, "Só a família real pode passar.")])
        elif nome == "Guarda do trono":
            if self.saida_aberta:
                self.falar([(nome, "A porta se abriu? Então o segredo do trono era verdade!")])
            else:
                self.falar([(nome, "Será que o segredo do trono é verdade?")])

    def usar_gaveta(self):
        if not self.tem_chave:
            self.falar([("", "Você abre a gaveta."),
                        ("Bilhete", "A chave está na gaveta. O meu trono é muito importante."),
                        ("", "Você pegou a chave.")],
                       ao_terminar=self.pegar_chave)
        else:
            self.falar([("", "A gaveta está vazia.")])

    def usar_trono(self):
        if self.saida_aberta:
            self.falar([("", "A chave já está encaixada no trono.")])
        elif self.tem_chave:
            self.falar([("", "Você encaixa a chave na fenda do trono."),
                        ("", "Ao longe, uma porta pesada se abre.")],
                       ao_terminar=self.abrir_saida)
            self.saida_aberta = True
        else:
            self.falar([("", "Um trono imponente, com uma fenda dourada no encosto.")])

    # ----------------------------------------------- consequências (callbacks)
    def soltar_papel(self):
        self.papel_caiu = True

    def abrir_quarto(self):
        self.quarto_aberto = True
        self._afastar_guarda(self.guardas["Guarda do quarto"])
        self.renderizar()

    def _afastar_guarda(self, guarda):
        # tira o guarda da frente da porta sem cair em cima do jogador
        for col, lin in [(11, 14), (11, 12), (11, 16), (11, 10)]:
            novo = pygame.Rect(col * Tamanho, lin * Tamanho, Tamanho, Tamanho)
            if self.rect_jogador is None or not novo.colliderect(self.rect_jogador.inflate(10, 10)):
                guarda.colocar(col, lin)
                return

    def pegar_chave(self):
        self.tem_chave = True

    def abrir_saida(self):
        self.saida_aberta = True
        self.renderizar()

    # ------------------------------------------------------------ desenho
    def camera(self, personagem):
        x = personagem.rect.centerx - self.janela.w // 2
        y = personagem.rect.centery - self.janela.h // 2
        x = max(0, min(x, self.mundo.w - self.janela.w))
        y = max(0, min(y, self.mundo.h - self.janela.h))
        return x, y

    def desenhar(self, tela, personagem):
        cx, cy = self.camera(personagem)
        tela.blit(self.superficie, (0, 0), pygame.Rect(cx, cy, self.janela.w, self.janela.h))

        if self.papel_caiu and not self.sabe_senha:
            tela.blit(self.imgs["papel"], (PAPEL_SENHA[0] * Tamanho - cx, PAPEL_SENHA[1] * Tamanho - cy))
        for g in self.guardas.values():
            tela.blit(self.imgs["guarda"], (g.coluna * Tamanho - cx, g.linha * Tamanho - cy))
        tela.blit(personagem.imagem, (personagem.rect.x - cx, personagem.rect.y - cy))

        # HUD (fixo na tela, sem câmera)
        if self.tem_chave:
            tela.blit(self.imgs["chave"], (self.janela.w - 60, 10))
        if self.dialogo:
            self.desenhar_dialogo(tela)
        elif self.alvo_proximo(personagem):
            dica = self.fonte_pequena.render("[E] Interagir", True, (255, 255, 255))
            tela.blit(dica, dica.get_rect(center=(self.janela.w // 2, self.janela.h - 30)))

    def desenhar_dialogo(self, tela):
        quem, texto = self.dialogo[self.dialogo_i]
        caixa = pygame.Rect(30, self.janela.h - 150, self.janela.w - 60, 130)
        pygame.draw.rect(tela, (20, 20, 28), caixa)
        pygame.draw.rect(tela, (210, 160, 0), caixa, 3)
        y = caixa.y + 12
        if quem:
            tela.blit(self.fonte.render(quem, True, (255, 205, 0)), (caixa.x + 20, y))
            y += 30
        for linha in quebrar_texto(texto, self.fonte, caixa.w - 40)[:3]:
            tela.blit(self.fonte.render(linha, True, (255, 255, 255)), (caixa.x + 20, y))
            y += 28
        cont = self.fonte_pequena.render("[E] continuar", True, (160, 160, 170))
        tela.blit(cont, (caixa.right - cont.get_width() - 15, caixa.bottom - 28))