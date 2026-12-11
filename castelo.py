import os
import random
import pygame
from array import array
import math
from Constantes import cores, Tamanho, Margem, MAPA_CASTELO, NPCS_CASTELO, PAPEL_SENHA

PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde o castelo.py está

SENHA = "Vossa majestade Kamiselina em sua glória!"

# salas escondidas
SALA_QUARTO = (3, 8, 11, 15)
SALA_COZINHA = (45, 49, 20, 24)
SALA_JARDIM = (22, 32, 1, 4)

# cama do rei
CAMA = (5, 11)

NOMES_IMAGENS = [
    "parede_castelo", "chao_castelo1", "chao_castelo2", "porta_quarto", "porta_cozinha",
    "porta_saida", "porta_aberta", "portao_jardim", "grama", "tapete",
    "trono", "gaveta", "pilar", "chave", "guarda", "papel",
]

# função que carrega individualmente
def carregar(nome, casas_largura = 1, casas_altura = 1):
    img = pygame.image.load(os.path.join(PASTA, "imagens", "castelo", nome)).convert_alpha()
    return pygame.transform.scale(img, (Tamanho * casas_largura, Tamanho * casas_altura))

# função para carregar todos os sprites do castelo
def carregar_castelo():
    imagens = {nome: carregar(nome + ".png") for nome in NOMES_IMAGENS}
    imagens["cama"] = carregar("cama.png", 2, 2)
    return imagens

# o pygame não quebra linha sozinho
def quebrar_texto(texto, fonte, largura):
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
        self.fonte = pygame.font.SysFont("arial", 22, bold = True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold = True)

        self.mundo = pygame.Rect(0, 0, len(MAPA_CASTELO[0]) * Tamanho, len(MAPA_CASTELO) * Tamanho)
        self.superficie = pygame.Surface((self.mundo.w, self.mundo.h)).convert()

        # lê o mapa
        self.solidos = {}
        self.objetos = {}
        self.portas = {}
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

        # a cama
        for dc in range(2):
            for dl in range(2):
                self.solidos[(CAMA[0] + dc, CAMA[1] + dl)] = pygame.Rect(
                    (CAMA[0] + dc) * Tamanho, (CAMA[1] + dl) * Tamanho, Tamanho, Tamanho)

        self.guardas = {nome: Guarda(nome, col, lin) for nome, col, lin in NPCS_CASTELO}
        self.rect_papel = pygame.Rect(PAPEL_SENHA[0] * Tamanho + 10, PAPEL_SENHA[1] * Tamanho + 10, 20, 20)

        # progresso da fase
        self.papel_caiu = False
        self.sabe_senha = False
        self.quarto_aberto = False
        self.tem_chave = False

        # cada chave tem um nome próprio para não contar a mesma duas vezes
        self.chaves = set()
        self.jardim_aberto = False
        self.desafio = None

        # o viajante fica dentro do jardim, atrás do portão
        self.viajante = Guarda("Viajante do tempo", 27, 2)
        self.saida_aberta = False
        self.concluido = False

        # diálogo
        self.dialogo = []
        self.dialogo_i = 0
        self.ao_terminar = None
        self.rect_jogador = None

        self.renderizar()

    # mapa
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
        pygame.draw.rect(self.superficie, cores["Preto"], area)

    def renderizar(self):
        # desenha o mundo inteiro numa surface
        rnd = random.Random(42)  # semente fixa o chão sai igual toda vez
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
                    self.superficie.blit(self.imgs["porta_aberta" if self.jardim_aberto else "portao_jardim"], pos)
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
        if not self.jardim_aberto:
            self._cobrir(SALA_JARDIM)
        if not self.quarto_aberto:
            self._cobrir(SALA_QUARTO)

    # entrada
    def entrar(self, personagem):
        personagem.rect.topleft = (self.inicio[0] * Tamanho + Margem, self.inicio[1] * Tamanho + Margem)
        self.concluido = False
        self.dialogo = []
        self.desafio = None

    # colisões
    def obstaculos(self, rect):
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
        if self.jardim_aberto:
            lista.append(self.viajante.rect)
        return lista

    # lógica
    def atualizar(self, personagem, mover, dx, dy):
        if self.desafio:
            self.desafio.atualizar()
            if self.desafio.resultado is not None:
                tipo, ganhou = self.desafio.tipo, self.desafio.resultado
                self.desafio = None
                if ganhou:
                    self.chaves.add(tipo)
                self.falar([("", "Você recebeu uma chave!" if ganhou else "Tente novamente.")])
            return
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
        if self.jardim_aberto:
            candidatos.append(("viajante", self.viajante.rect))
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

        # o teste só começa depois que o viajante termina de falar
        if alvo == "viajante":
            if "quiz" not in self.chaves:
                self.falar([("Viajante", "Psst... fale baixo! Não sou um guarda de verdade. Sou um viajante do tempo, assim como você."),
                            ("Viajante", "Estou preso nesta época há algum tempo e encontrei uma das chaves deste castelo."),
                            ("Viajante", "Preciso ter certeza de que você veio de outra era. Que tal um teste sobre programação em Python?"),
                            ("Viajante", "Se responder corretamente, a chave será sua.")], lambda: setattr(self, "desafio", Quiz()))
            else:
                self.falar([("Viajante", "Boa sorte na sua viagem!")])
        elif alvo in self.guardas:
            self.falar_com(alvo)
        elif alvo == "T":
            self.usar_trono()
        elif alvo == "g":
            self.usar_gaveta()
        elif alvo == "S" and not self.saida_aberta:
            self.falar([("", "A porta de saída está trancada.")])
        elif alvo == "S" and self.saida_aberta:
            self.falar([("", "A porta está aberta.")])

        # abre o portão e atualiza o mapa e as colisões
        elif alvo == "H":
            self.jardim_aberto = True
            self.solidos.pop((27, 5), None)
            self.renderizar()

    # diálogo
    def falar(self, falas, ao_terminar = None):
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
                           ao_terminar = self.soltar_papel)
            elif not self.sabe_senha:
                self.falar([(nome, "Senha? Que senha? Eu não falei nada!")])
            else:
                self.falar([(nome, "Eu não disse nada. Você não ouviu nada.")])
        elif nome == "Guarda do quarto":
            if self.quarto_aberto:
                self.falar([(nome, "Pode entrar.")])
            elif self.sabe_senha:
                self.falar([("Você", SENHA), (nome, "Entendi, pode entrar.")], ao_terminar = self.abrir_quarto)
            else:
                self.falar([(nome, "Não pode entrar!")])
        elif nome == "Guarda da cozinha":
            self.falar([(nome, "Olá."),
                        (nome, "Ouvi dizer que a chave para sair do castelo está no quarto do rei."),
                        (nome, "Mas ninguém pode entrar lá.")])

        # o guarda entrega a chave depois dos três níveis de memória
        elif nome == "Guarda da familia real":
            if "memoria" in self.chaves:
                self.falar([(nome, "Você já provou seu valor.")])
            else:
                self.falar([(nome, "Hey, você! Se você se provar para mim, te darei uma chave. Ela parece destinada a você.")], lambda: setattr(self, "desafio", Memoria((3, 5, 7))))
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
                       ao_terminar = self.pegar_chave)
        else:
            self.falar([("", "A gaveta está vazia.")])

    # confere as três chaves antes de liberar a saída
    def usar_trono(self):
        if self.saida_aberta:
            self.falar([("", "As três chaves já estão encaixadas no trono.")])
        elif len(self.chaves) == 3:
            self.falar([("", "Você encaixa as três chaves nas fendas do trono."),
                        ("", "Ao longe, uma porta pesada se abre.")],
                       ao_terminar = self.abrir_saida)
        else:
            self.falar([("", "São necessárias três chaves para abrir a saída.")])

    # consequências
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
        self.chaves.add("gaveta")

    def abrir_saida(self):
        self.saida_aberta = True
        self.renderizar()

    # desenho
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

        if self.jardim_aberto:
            tela.blit(self.imgs["guarda"], (self.viajante.rect.x-cx, self.viajante.rect.y-cy))
        if self.tem_chave:
            tela.blit(self.imgs["chave"], (self.janela.w - 60, 10))
        if self.desafio:
            self.desafio.desenhar(tela)
        elif self.dialogo:
            self.desenhar_dialogo(tela)
        elif self.alvo_proximo(personagem):
            dica = self.fonte_pequena.render("[E] Interagir", True, cores["Branco"])
            tela.blit(dica, dica.get_rect(center = (self.janela.w // 2, self.janela.h - 30)))

    def desenhar_dialogo(self, tela):
        quem, texto = self.dialogo[self.dialogo_i]
        caixa = pygame.Rect(30, self.janela.h - 150, self.janela.w - 60, 130)
        pygame.draw.rect(tela, cores["Fundo Painel"], caixa)
        pygame.draw.rect(tela, cores["Borda Dourada"], caixa, 3)
        y = caixa.y + 12
        if quem:
            tela.blit(self.fonte.render(quem, True, cores["Dourado Diálogo"]), (caixa.x + 20, y))
            y += 30
        for linha in quebrar_texto(texto, self.fonte, caixa.w - 40)[:3]:
            tela.blit(self.fonte.render(linha, True, cores["Branco"]), (caixa.x + 20, y))
            y += 28
        cont = self.fonte_pequena.render("[E] continuar", True, cores["Texto Secundário"])
        tela.blit(cont, (caixa.right - cont.get_width() - 15, caixa.bottom - 28))

    def tecla_desafio(self, tecla):
        self.desafio.tecla(tecla)

# perguntas do viajante, com quatro alternativas e o número da resposta certa
class Quiz:
    tipo = 'quiz'
    perguntas = [
        ('Qual o resultado de len([2, 4, 6])?', ('2', '3', '6', 'Erro'), 2),
        ('Qual palavra cria uma função em Python?', ('func', 'function', 'def', 'class'), 3),
        ('Qual o resultado de 7 % 3?', ('1', '2', '3', '0'), 1),
        ('Qual estrutura guarda pares chave e valor?', ('lista', 'tupla', 'set', 'dicionário'), 4),
        ('Qual o resultado de list(range(3))?', ('[1, 2, 3]', '[0, 1, 2]', '[0, 1, 2, 3]', '[3]'), 2)]

    def __init__(self):
        self.i = 0
        self.resultado = None

    def atualizar(self):
        pass

    def tecla(self, tecla):
        if tecla == pygame.K_ESCAPE:
            self.resultado = False
        n = numero(tecla)
        if n and self.resultado is None:
            if n != self.perguntas[self.i][2]:
                self.resultado = False
            else:
                self.i += 1
                if self.i == len(self.perguntas):
                    self.resultado = True

    def desenhar(self, tela):
        if self.resultado is not None:
            return
        q, op, _ = self.perguntas[self.i]
        painel(tela, [f'Viajante do tempo — Python {self.i+1}/{len(self.perguntas)}', q, *[f'{i+1}. {v}' for i, v in enumerate(op)], 'Responda com 1–4 | ESC: cancelar'])

# aceita tanto os números de cima do teclado quanto os do teclado numérico
def numero(tecla):
    for i, k in enumerate((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4), 1):
        if tecla == k:
            return i
    for i, k in enumerate((pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4), 1):
        if tecla == k:
            return i
    return 0

# painel compartilhado pelos dois desafios do castelo
def painel(tela, linhas, rodape = None):
    if rodape:
        linhas = [*linhas, rodape]
    w, h = tela.get_size()
    r = pygame.Rect(0, 0, min(w-40, 850), min(h-40, 400))
    r.center = (w//2, h//2)
    pygame.draw.rect(tela, cores["Fundo Desafio"], r, border_radius = 12)
    pygame.draw.rect(tela, cores["Borda Desafio"], r, 3, border_radius = 12)
    fonte = pygame.font.SysFont('arial', 24, bold = True)
    for i, linha in enumerate(linhas):
        img = fonte.render(linha, True, cores["Texto Desafio"])
        tela.blit(img, img.get_rect(center = (r.centerx, r.y+35+i*43)))

# o guarda toca uma sequência e o jogador precisa repetir usando os números
class Memoria:
    tipo = 'memoria'

    def __init__(self, niveis = (3, 5, 7), limite = 0):
        self.niveis = niveis
        self.nivel = 0
        self.resultado = None
        self.limite = limite
        self.sons = []

        # cria as quatro notas sem precisar de arquivos de som
        formato = pygame.mixer.get_init()
        if formato and formato[1] == -16:
            taxa, _, canais = formato
            for freq in (330, 440, 550, 660):
                dados = array('h')
                for i in range(int(taxa*.28)):
                    v = int(6500*math.sin(2*math.pi*freq*i/taxa)*min(1, i/200, (taxa*.28-i)/200))
                    dados.extend([v]*canais)
                self.sons.append(pygame.mixer.Sound(buffer = dados.tobytes()))
        self.iniciar()

    # sorteia uma sequência nova para o nível atual
    def iniciar(self):
        self.seq = [random.randint(1, 4) for _ in range(self.niveis[self.nivel])]
        self.i = 0
        self.exibido = -1
        self.fase = 'ver'
        self.quadro = 0
        self.luz = 0

    def tocar(self, n):
        if self.sons:
            self.sons[n-1].play()

    def atualizar(self):
        if self.resultado is not None:
            return
        self.quadro += 1

        # toca cada nota uma vez e deixa um intervalo entre elas
        if self.fase == 'ver':
            i = (self.quadro-1)//42
            if i >= len(self.seq):
                self.fase = 'responder'
                self.quadro = 0
                self.luz = 0
            else:
                if i != self.exibido:
                    self.exibido = i
                    self.tocar(self.seq[i])
                self.luz = self.seq[i] if (self.quadro-1)%42 < 24 else 0
        elif self.limite and self.quadro > self.limite*60:
            self.resultado = False

    def tecla(self, tecla):
        if tecla == pygame.K_ESCAPE:
            self.resultado = False
        n = numero(tecla)
        if not n or self.fase != 'responder' or self.resultado is not None:
            return
        self.tocar(n)

        # qualquer resposta errada encerra a tentativa
        if n != self.seq[self.i]:
            self.resultado = False
            return
        self.i += 1
        if self.i == len(self.seq):
            self.nivel += 1

            # só termina com sucesso depois de passar por todos os níveis
            if self.nivel == len(self.niveis):
                self.resultado = True
            else:
                self.iniciar()

    def desenhar(self, tela):
        if self.resultado is not None:
            return
        painel(tela, [f'Memória sonora — nível {self.nivel+1}/{len(self.niveis)}', 'Observe e escute' if self.fase == 'ver' else f'Repita a sequência: {self.i}/{len(self.seq)}', '', '', '', '', '', 'Teclas 1, 2, 3, 4'])
        w, h = tela.get_size()
        f = pygame.font.SysFont('arial', 32, bold = True)
        for n in range(1, 5):
            r = pygame.Rect(w//2-210+(n-1)*110, h//2-65, 90, 90)
            pygame.draw.rect(tela, cores["Memória Acesa"] if self.luz == n else cores["Memória Apagada"], r, border_radius = 8)
            img = f.render(str(n), True, cores["Branco"])
            tela.blit(img, img.get_rect(center = r.center))
