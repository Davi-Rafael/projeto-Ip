# TimeStreaks

## Membros da equipe:
- Leandro Henrique Peixoto da Silva Borba <lhpsb@cin.ufpe.br>
- Gabriel Henrique Pereira Da Silva <Ghps3@cin.ufpe.br>
- Davi Rafael Moura da Silva <drms@cin.ufpe.br>
- Isaque Gabriel Espindola Rocha <iger@cin.ufpe.br>
- Erick Unkelbach <eus@cin.ufpe.br>

## Descrição Geral do Projeto
A ideia do projeto é ser um jogo estilo retrô 2D, que é composto de um total de 3 partes. Ele foi feito utilizando, principalmente, a biblioteca do Pygame, sendo contextualizado em uma ruptura temporal, onde o jogador se encontra tendo que ajustar eventos através do tempo para corrigir as instabilidades temporais.

## Como rodar
Requisito: Python3 e git.
### 1. Baixe o projeto
``` bash
git clone https://github.com/Davi-Rafael/projeto-Ip.git
cd projeto-Ip
```

### 2. Crie um ambiente virtual (Opcional, porém recomendado)
``` bash
python -m venv venv
```

### 3. Inicializar o ambiente virtual
#### Windows:
``` bash
.\venv\Scripts\activate
```
#### Linux:
``` bash
source venv/bin/activate
```

### 4. Instale as dependências
``` bash
pip install -r requirements.txt
```

### 5. Rode o jogo
``` bash
python Main.py
```

## Arquitetura do projeto

O código foi organizado da seguinte forma:

- Main -> Looping principal com HUD, inventário e troca de cenários
- Constantes -> Portais, cores, posições, FPS, tamanhos e a velocidade
- Classes -> Criação do personagem no labirinto e da classe dos coletáveis
- gemas -> A criação das gemas como coletáveis
- castelo -> A fase 1 com os NPCs, chave e senha
- hub -> A área de transição de cenários(linhas temporais)
- futuro -> A fase 3 com o boss em formato bullet hell
- segredos -> Sala secreta
- imagens/ -> Pasta com sprites, tiles, áudio e imagens das cenas do jogo

## Imagens

### Tela inicial
![Inicial](imagens/readme/inicio.png)
### Fase 1
![Fase 1](imagens/readme/fase1-preview.png)
### Fase 2
![Fase 2](imagens/readme/fase2-preview.png)
### Fase 3
![Fase 3](imagens/readme/fase3-preview.png)

## Ferramentas:
- Discord: Interação entre o grupo e monitores
- Whatsapp: Ferramenta de comunicação principal utilizada pelo grupo durante o projeto
- Visual Studio Code: Editor de código utilizado pela equipe pela familiaridade que todos tinham
- Python: Linguagem utilizada na disciplina e no projeto
- GitHub: Plataforma de versionamento Git utilizada para rastreamento e organização de versões e do progresso. Além de permitir que cada integrante atuasse em suas respectivas funções em suas branches.

## Bibliotecas usadas

- Pygame: Principal biblioteca usada, fornecendo os recursos necessários para gráficos e interação com o usuário
- OpenCv: Utilizada para rodar vídeo já que o pygame não dispõe da função
- OS: Nativa do python e permitiu a montagem do caminho dos arquivos para carregar os sprites
- Random: Nativa do python e foi usada para gerar uma semente fixa na variação do chão e para o boss final
- Math: Nativa do python e foi usada para os cálculos das balas do boss final
- Time: Nativa do python e usada para sincronizar o vídeo

## Divisão do trabalho

| Integrante | Contribuições |
|---|---|
| Leandro | Design visual e identidade do jogo |
| Gabriel | Desenvolvimento da 2ª fase, ambientada em um Labirinto |
| Davi | Desenvolvimento da 1ª fase, de estilo puzzle|
| Isaque | Sistema de coletáveis e inimigos do labirinto|
| Erick | Desenvolvimento da 3ª fase, no estilo bullet hell e das fases secretas |

## Conceitos da disciplina que foram usados

| Conceito | Onde foi usado |
|---|---|
| Variáveis e tipos de dados | Constantes de tela, velocidade, FPS |
| Condicionais (`if/elif/else`) | Tratamento de teclas, colisões e entre outros em `Main.py` e `castelo.py` |
| Laços (`for`/`while`) | Loop principal do jogo; leitura do mapa linha a linha |
| Listas e matrizes | Mapas das fases, listas de paredes, armadilhas e coletáveis |
| Dicionários | Utilizado nas Cores em `Constantes.py` |
| Strings | Mapas em texto e diálogos dos NPCs (`quebrar_texto` em `castelo.py`) |
| Funções | `mover`, `coletar`, `hud`, `carregar`, entre outras (`Main.py`) |
| Classes e objetos (POO) | `CriarPersonagemLabirinto`, `Coletavel`, `Castelo`, `Hub`, `Futuro` |

## Desafios e Lições aprendidas

**Qual foi o maior erro cometido durante o projeto? Como lidamos com ele?**

O maior erro cometido durante o projeto foi a demora na divisão geral de quem ficaria responsável por qual parte. Isso atrasou muito o andamento geral do projeto. Perto da ultima semana, após as outras disciplinas terem terminado, conseguimos organizar melhor e o projeto avançou com fluidez.

**Qual foi o maior desafio enfrentado durante o projeto? Como lidamos com ele?**

O maior desafio foi o uso da biblioteca Pygame, completamente nova para todos nós. Mas é importante pontuar o uso do GitHub e versionamentos com Git. Para solucionar esse déficit, no inicio do projeto, ao invés de começar diretamente a tentar pôr as ideias em prática, nós tiramos um tempo para se habituar as ferramentas que seriam utilizadas.

**Quais as lições aprendidas?**

Aprendemos, principalmente, a trabalhar em equipe com o versionamento no GitHub. Entendemos o conceito de pull request e sempre analisamos e testamos o código antes de integrá-lo a Main.
