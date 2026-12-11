import math
import pygame
from Constantes import cores, Tamanho



class Hub:
    def __init__(self, largura, altura, mapa, segredos, portais):
        # recebe os dados do main em vez de depender do antigo extras
        self.mapa, self.def_segredos, self.portais = mapa, segredos, portais
        self.paredes = []      # paredes e pilares (obstáculos)
        self.segredos = {}     # letra -> rect da entrada secreta
        self.fonte = pygame.font.SysFont("arial", 24, bold = True)
        self.fonte_pequena = pygame.font.SysFont("arial", 18, bold = True)
        self.fundo = pygame.Surface((largura, altura)).convert()
        self._montar_fundo()

    def _montar_fundo(self):
        meio = len(self.mapa[0]) // 2
        for lin, texto in enumerate(self.mapa):
            for col, letra in enumerate(texto):
                r = pygame.Rect(col * Tamanho, lin * Tamanho, Tamanho, Tamanho)
                if letra in "#xy":
                    pygame.draw.rect(self.fundo, cores["Parede Hub"], r)
                    pygame.draw.rect(self.fundo, cores["Borda Parede Hub"], r, 2)
                    pygame.draw.line(self.fundo, cores["Borda Parede Hub"], (r.x, r.y + 20), (r.right, r.y + 20), 2)
                    if letra == "#":
                        self.paredes.append(r)
                    else:  # parede rachada: parece parede, mas dá pra atravessar
                        self.segredos[letra] = r
                        pygame.draw.lines(self.fundo, cores["Rachadura Hub"], False,
                                          [(r.x + 10, r.y + 3), (r.x + 20, r.y + 18), (r.x + 14, r.y + 28), (r.x + 28, r.y + 38)], 2)
                else:
                    tapete = col == meio or lin == 7  # cruz de tapete ligando os portais
                    cor = cores["Tapete Hub"] if tapete else (cores["Piso Hub Claro"] if (col + lin) % 2 == 0 else cores["Piso Hub Escuro"])
                    pygame.draw.rect(self.fundo, cor, r)
                    if letra == "o":
                        pygame.draw.circle(self.fundo, cores["Sombra Pilar"], (r.centerx + 3, r.centery + 4), 17)
                        pygame.draw.circle(self.fundo, cores["Pilar Hub"], r.center, 17)
                        pygame.draw.circle(self.fundo, cores["Brilho Pilar"], (r.centerx - 4, r.centery - 5), 6)
                        self.paredes.append(r)

        # desenha apenas os portais que devem aparecer no hub
        for nome, col, lin, liberado, destino in self.portais:
            if destino == "nexus":
                continue   # runas no chão em volta dos portais
            centro = (col * Tamanho + Tamanho // 2, lin * Tamanho + Tamanho // 2)
            pygame.draw.circle(self.fundo, cores["Runa Hub"], centro, 38, 2)
            pygame.draw.circle(self.fundo, cores["Runa Externa Hub"], centro, 46, 1)

    def segredo_em(self, rect):
        """Devolve (sala, casa_de_volta) se o jogador está numa parede rachada; senão None."""
        for letra, r in self.segredos.items():
            if r.collidepoint(rect.center):
                return self.def_segredos[letra]
        return None

    def _escrever(self, tela, texto, fonte, cor, centro):
        img = fonte.render(texto, True, cor)
        tela.blit(img, img.get_rect(center = centro))

    def desenhar(self, tela, portais, resumo, t):
        # resumo: {destino: (gemas_pegas, gemas_total)}
        tela.blit(self.fundo, (0, 0))
        for nome, area, liberado, destino in portais:
            cx, cy = area.center
            cor = cores["Dourado"] if liberado else cores["Texto Inativo"]
            pygame.draw.circle(tela, cores["Fundo Portal"], (cx, cy), 27)
            for i in range(3):
                a = t * 2 + i * 2.1
                pygame.draw.circle(tela, cor, (cx + int(math.cos(a) * 16), cy + int(math.sin(a) * 16)), 6 if liberado else 4)
            pygame.draw.circle(tela, cor, (cx, cy), 27, 3)
            self._escrever(tela, nome, self.fonte, cor, (cx, area.top - 30))
            if destino in resumo:
                pegas, total = resumo[destino]
                self._escrever(tela, f"{pegas}/{total} gemas", self.fonte_pequena, cores["Ciano Cristal"] if liberado else cor, (cx, area.bottom + 32))
            if not liberado:
                self._escrever(tela, "bloqueado", self.fonte_pequena, cor, (cx, cy))
