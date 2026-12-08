import pygame


class CriarPersonagemLabirinto():
    def __init__(self, caminho_imagem, largura, tamanho, posicaox, posicaoy):
        self.rect = pygame.Rect(posicaox, posicaoy, largura, tamanho)
        imagem = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência
        self.imagem = pygame.transform.scale(imagem, (largura, tamanho))  # ajusta ao tamanho do retangulo

    def DesenharNaTela(self, tela):
        tela.blit(self.imagem, self.rect)  # desenha a imagem na posição do retangulo


# Classe para criar o retângulo / personagem que vai andar pelo labirinto


class Coletavel:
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
