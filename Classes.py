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
    def __init__(self, nome, fase, coluna, linha, tamanho_do_mapa):
        self.nome = nome
        self.fase = fase
        self.coletado = False

        #Posição do coletavel
        x = coluna * tamanho_do_mapa
        y = linha * tamanho_do_mapa

        #É o retangulo de colisão dele
        self.rect = pygame.Rect(x + 10, y + 10, 20, 20)

    def DesenharNaTela(self, tela, cor):
        if not self.coletado:
            pygame.draw.rect(tela, cor, self.rect)
