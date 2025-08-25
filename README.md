🎮 RogueLite Tutor Test
=======================

Projeto em **PgZero** que atende ao **"Python. Teste para tutores"**.\
Gênero: **platformer** (visão lateral) com grade, pulo, patrulha de inimigos, **menu** e **áudio**.

* * * * *

📋 Requisitos
-------------

-   **Python** 3.8+

-   **PgZero**

-   Apenas: `pgzero`, `math`, `random` e a exceção `from pygame import Rect`

-   **Sem** uso direto de Pygame (além do `Rect`)

-   Windows, macOS ou Linux

* * * * *

🚀 Instalação e Configuração
----------------------------

1.  **Clone o repositório**

    `git clone <seu-repo.git>
    cd project`

2.  **(Opcional) Crie um ambiente virtual**

    `python -m venv .venv
    source .venv/bin/activate   # macOS/Linux
    .venv\Scripts\activate      # Windows`

3.  **Instale o PgZero**

    `pip install pgzero`

4.  **Garanta a estrutura de assets**

    `project/
      main.py
      images/...
      sounds/...
      music/...`

* * * * *

🕹️ Como jogar
--------------

-   **Mover**: ←/→ ou **A/D**

-   **Pular**: **↑**

-   **Objetivo**: sair do lado esquerdo e alcançar a **borda direita** para vencer.

-   **Perde** ao colidir com um inimigo **estando no chão**.

* * * * *

🔊 Áudio
--------

-   **Música da partida**: `music/theme.mp3`

    -   Começa ao clicar em **Start Game** ou **Reiniciar**

    -   **Para** no **menu**, **vitória** ou **game over**

-   **Clique de UI**: `sounds/click.wav`

    -   O código tenta **repetir** cliques curtíssimos; se o áudio for quase zero, há **fallback** via `pgzero.tone`

-   **Vitória**: `sounds/game-won.wav`

-   **Game Over (opcional)**: `sounds/game-over.*` (usado se existir)

-   Botão **Audio ON/OFF** alterna **música** e **SFX**; o clique do próprio botão **toca som** mesmo ao alternar (comportamento intencional)


🎯 Rodando o Projeto
--------------------

`pgzrun main.py
# ou, se pgzrun não estiver no PATH:
python -m pgzero main.py`

* * * * *

🛠 Principais Tecnologias Utilizadas
------------------------------------

-   **PgZero**: engine (imagens, música, sons, loop)

-   **math / random**: utilidades e aleatoriedade

-   **pygame.Rect**: colisão (exceção permitida)

* * * * *

🔍 Checklist do Teste
---------------------

-   Menu com **Start Game**, **Audio ON/OFF**, **Exit** ✅

-   **Música** e **SFX** ✅

-   **Vários inimigos** que patrulham território ✅

-   Classes próprias de **movimento** e **animação por sprites** (`idle`, `walk`) ✅

-   **Movimento suave** em grade 16×16 + **pulo** com gravidade ✅

-   **Vitória** (borda direita) e **Derrota** (colisão no chão) ✅

-   Código **original**, nomes em **inglês**, PEP8 ✅

* * * * *

🧩 Notas Técnicas
-----------------

-   **Grid** de 16 px; deslocamento célula a célula com suavização

-   **Player**: física simples (gravidade + `JUMP_V0`), animação por estado e direção

-   **Enemies**: patrulha horizontal em retângulos de 1 linha (`PLAY_ROW`)

-   **DirectedAnimator**: troca de frames a `ANIM_FPS` por estado/direção

-   **Estados**: `menu`, `play`, `gameover`, `win`

-   **Colisão**: `Rect.colliderect` entre hero e inimigos

* * * * *

📦 Empacotar para envio
-----------------------

**Não** inclua `.venv`, caches e metadados.

`zip -r project.zip .\
  -x ".venv/*" "__pycache__/*" "*.pyc" "*/.DS_Store" "*/dist-info/*" "*/egg-info/*"`

`.gitignore` sugerido:

`.venv/
__pycache__/
*.pyc
.DS_Store
*.dist-info/
*.egg-info/ `

* * * * *

🛠 Solução de Problemas
-----------------------

-   **Sem som/música**: verifique caminhos e volume do sistema

-   **Clique curto demais**: já há **looping** e **fallback** via tom; se necessário, use um `click.wav` de 50--150 ms

-   **Sprites faltando**: o código faz **fallback** para o primeiro frame; para melhor fluidez, preencha a sequência completa

* * * * *

**Desenvolvido por David Silva** 🚀
