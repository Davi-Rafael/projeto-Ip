from Constantes import cores
import math
import pygame
from Classes import Coletavel


class Gema(Coletavel):
    """Cristal opcional. Usa a mesma colisão do Coletavel; só muda o desenho (com câmera)."""

    def __init__(self, fase, coluna, linha, tamanho_do_mapa):
        super().__init__("Gema", fase, coluna, linha, tamanho_do_mapa)
        self.coluna = coluna
        self.linha = linha

    def desenhar_camera(self, tela, cx, cy, t):
        # cx, cy = deslocamento da câmera (0, 0 onde não há câmera); t = tempo em segundos
        if self.coletado:
            return
        x = self.rect.centerx - cx
        y = self.rect.centery - cy + math.sin(t * 3) * 3
        pontos = [(x, y - 14), (x + 10, y), (x, y + 14), (x - 10, y)]
        pygame.draw.polygon(tela, cores["Ciano Cristal"], pontos)
        pygame.draw.polygon(tela, cores["Branco"], pontos, 2)
