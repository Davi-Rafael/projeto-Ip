# TimeStreaks

## Membros da equipe:
- Leandro Henrique Peixoto da Silva Borba <lhpsb@cin.ufpe.br>
- Gabriel Henrique Pereira Da Silva <Ghps3@cin.ufpe.br>
- Davi Rafael Moura da Silva <drms@cin.ufpe.br>
- Isaque Gabriel Espindola Rocha <iger@cin.ufpe.br>
- Erick Unkelbach <eus@cin.ufpe.br>

## Descrição Geral do Projeto

O TimeStreaks é um jogo de aventura 2D com estética retrô, desenvolvido em Python utilizando principalmente a biblioteca Pygame. O jogo é contextualizado em uma ruptura temporal, na qual o jogador precisa explorar diferentes períodos históricos e corrigir instabilidades nas linhas do tempo.

A partir de uma área central (Hub), o jogador pode acessar três fases principais em qualquer ordem, cada uma com uma temática e mecânicas distintas:

- Castelo medieval: exploração, resolução de enigmas, interação com NPCs.
- Labirinto pré-histórico: stealth, coleta de itens e desvio de inimigos e armadilhas.
- Arena Futuristica: combate no estilo bullet hell, envolvendo desvio de projéteis e devolução de ataques ao chefe.

Após a conclusão das fases principais, o jogador pode acessar o Nexus, uma área que reúne elementos das diferentes linhas temporais em um desafio final.

O jogo também possui salas secretas, gemas colecionáveis e habilidades desbloqueáveis.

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

O projeto foi organizado de maneira modular da seguinte forma


| `Main.py` | Loop principal, gerenciamento de eventos, HUD, inventário, progressão e transição entre cenários. |
| `Constantes.py` | Configurações gerais, mapas, dimensões, cores, velocidades e FPS. |
| `Classes.py` | Definição das classes utilizadas na representação do personagem e dos objetos do jogo. |
| `gemas.py` | Criação e gerenciamento das gemas colecionáveis. |
| `castelo.py` | Fase medieval, NPCs, enigmas, chaves e desafios de memória. |
| `hub.py` | Área central responsável pela conexão entre as linhas temporais. |
| `futuro.py` | Fase futurista, movimentação do chefe, projéteis e mecânicas de combate. |
| `segredos.py` | Gerenciamento das salas secretas e suas interações. |
| `nexus.py` | Batalha final, padrões de ataque e desafios que combinam elementos das fases anteriores. |
| `imagens/` | Recursos gráficos e audiovisuais utilizados pelo jogo. |
| `requirements.txt` | Dependências necessárias para a execução do projeto. |

A orientação a objetos foi utilizada para representar as diferentes entidades e fases do jogo, permitindo que cada objeto possua seus próprios atributos e métodos.

O arquivo principal é responsável por integrar esses módulos, controlar o estado atual do jogo e coordenar a execução das funcionalidades.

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

Aprendemos, principalmente, a trabalhar em equipe com o versionamento no GitHub e a importância da modularização e da orientação a objetos em projetos de maior dimensão. A separação das funcionalidades em diferentes arquivos permitiu que os integrantes trabalhassem simultaneamente em partes distintas do jogo.. Entendemos o conceito de pull request e sempre analisamos e testamos o código antes de integrá-lo a Main, uma vez que alterações em uma parte do sistema poderiam afetar outras mecânicas do jogo..

