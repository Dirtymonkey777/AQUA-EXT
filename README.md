<p align="center"><a href="#aqua-chess"><img src="docs/assets/banner-pt.png" alt="AQUA CHESS, programa gratuito para revisar partidas de xadrez com o Stockfish" width="100%"></a></p>

<p align="center">
  <b>Português</b> · <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-00E6E0?style=flat-square&labelColor=0C1418" alt="Windows 10 e 11">
  <img src="https://img.shields.io/badge/Python-3.12-00E6E0?style=flat-square&labelColor=0C1418" alt="Python 3.12">
  <img src="https://img.shields.io/badge/engine-Stockfish%2017.1-00E6E0?style=flat-square&labelColor=0C1418" alt="Stockfish 17.1">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-GPL%20v3-00E6E0?style=flat-square&labelColor=0C1418" alt="Licença GPL v3"></a>
</p>

# AQUA EXT

Programas de código aberto para estudar e melhorar no jogo. Escolha um produto:

<p align="center"><a href="#aqua-chess"><img src="docs/assets/card-aqua-chess-pt.png" alt="AQUA CHESS: revise partidas em PGN, refaça seus erros e treine contra o Stockfish" width="86%"></a></p>

## AQUA CHESS

O **AQUA CHESS** é um programa gratuito de análise de partidas de xadrez para Windows. Você abre o PGN de uma partida encerrada, o Stockfish avalia cada lance e os seus erros viram exercícios. Tudo roda no seu computador, sem conta e sem enviar suas partidas para lugar nenhum.

### Revise a partida lance a lance

![Tela de revisão do AQUA CHESS com o lance jogado, o melhor lance e o gráfico da partida](docs/assets/review-pt.png)

- Abra um arquivo PGN, cole o texto ou comece pela partida de exemplo.
- Cada lance recebe uma nota: melhor, bom, imprecisão, erro ou erro grave.
- As setas comparam o que foi jogado com o melhor lance, e o painel mostra a continuação.
- Clique no gráfico para ir direto ao momento em que a partida virou.

### Refaça os seus erros

![Tela de exercícios do AQUA CHESS pedindo um lance melhor que o jogado na partida](docs/assets/mistakes-pt.png)

O programa volta à posição antes de cada erro e pede um lance melhor. A resposta não precisa ser idêntica à da engine: qualquer lance que mantenha a posição é aceito.

### Treine contra o Stockfish

![Partida de treino contra o Stockfish no AQUA CHESS](docs/assets/train-pt.png)

Escolha a cor e um nível de 0 a 20. Não há dicas durante a partida. No fim, salve o PGN ou mande a partida direto para a revisão.

### Como instalar

Ainda não há um instalador desta versão publicado. Por enquanto, gere o programa a partir do código. Você precisa do Windows 10 ou 11 de 64 bits, do [Git](https://git-scm.com/downloads) e do [Python 3.12](https://www.python.org/downloads/).

```powershell
git clone https://github.com/Dirtymonkey777/AQUA-EXT.git
```

```powershell
cd AQUA-EXT\aqua-chess
```

```powershell
powershell -ExecutionPolicy Bypass -File build\build.ps1
```

O script instala as dependências em uma pasta isolada, baixa o Stockfish 17.1 oficial, roda os testes e cria `dist\AquaChess\AquaChess.exe`, além de um `.zip` pronto para copiar.

### Perguntas frequentes

<details>
<summary><b>Como consigo o PGN das minhas partidas?</b></summary><br>

Sites como Chess.com e Lichess permitem baixar o PGN depois que a partida termina. Procure a opção de compartilhar ou exportar na página da partida.
</details>

<details>
<summary><b>Posso analisar uma partida em andamento?</b></summary><br>

Não. O programa só abre partidas com resultado final e não lê a tela nem outros programas.
</details>

<details>
<summary><b>Como as notas são calculadas?</b></summary><br>

Pelas chances de vitória que o lance entregou, em pontos percentuais: a partir de 10 é imprecisão, de 20 é erro e de 30 é erro grave. A conversão da avaliação em chances usa a curva publicada pelo Lichess. Com mais tempo por posição, a análise fica mais precisa.
</details>

<details>
<summary><b>Funciona sem internet?</b></summary><br>

Sim. A internet só é usada durante a instalação, para baixar as dependências e o Stockfish.
</details>

### Para desenvolvedores

| Pasta | Conteúdo |
|---|---|
| [`aqua-chess/aquastudy/core`](aqua-chess/aquastudy/core) | leitura de PGN, avaliação dos lances e comunicação com o Stockfish |
| [`aqua-chess/aquastudy/ui`](aqua-chess/aquastudy/ui) | interface em Qt (PySide6) |
| [`aqua-chess/tests`](aqua-chess/tests) | testes, incluindo a engine real e a interface |
| [`docs`](docs) | página do projeto |

Encontrou um problema ou tem uma ideia? [Abra uma issue](https://github.com/Dirtymonkey777/AQUA-EXT/issues).

## Licença

[GPL v3](LICENSE). O AQUA CHESS usa [Stockfish](https://stockfishchess.org), [python-chess](https://github.com/niklasf/python-chess) e [Qt](https://www.qt.io/qt-for-python). Os detalhes estão em [componentes de terceiros](aqua-chess/LICENSES/THIRD_PARTY.md).
