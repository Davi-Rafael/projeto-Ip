import pygame


class CriarPersonagemLabirinto():
    def __init__(self, caminho_imagem, largura, tamanho, posicaox, posicaoy):
        self.rect = pygame.Rect(posicaox, posicaoy, largura, tamanho)
        imagem = pygame.image.load(caminho_imagem).convert_alpha()  # convert_alpha mantém a transparência
        self.imagem = pygame.transform.scale(imagem, (largura, tamanho))  # ajusta ao tamanho do retangulo

    def DesenharNaTela(self, tela):
        tela.blit(self.imagem, self.rect)  # desenha a imagem na posição do retangulo


# Classe para criar o retângulo / personagem que vai andar pelo labirinto
