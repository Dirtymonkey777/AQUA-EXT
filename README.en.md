<p align="center"><a href="#aqua-chess"><img src="docs/assets/banner-en.png" alt="AQUA CHESS, a free program that reviews chess games with Stockfish" width="100%"></a></p>

<p align="center">
  <a href="README.md">Português</a> · <b>English</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-00E6E0?style=flat-square&labelColor=0C1418" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.12-00E6E0?style=flat-square&labelColor=0C1418" alt="Python 3.12">
  <img src="https://img.shields.io/badge/engine-Stockfish%2017.1-00E6E0?style=flat-square&labelColor=0C1418" alt="Stockfish 17.1">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL%20v3-00E6E0?style=flat-square&labelColor=0C1418" alt="GPL v3 license"></a>
</p>

# AQUA EXT

Open-source programs that help you study and get better at the game. Pick a product:

<p align="center"><a href="#aqua-chess"><img src="docs/assets/card-aqua-chess-en.png" alt="AQUA CHESS: review PGN games, retry your mistakes and practise against Stockfish" width="86%"></a></p>

## AQUA CHESS

**AQUA CHESS** is a free chess game analysis program for Windows. Open the PGN of a finished game, let Stockfish judge every move, and turn your mistakes into exercises. Everything runs on your computer, with no account and without sending your games anywhere.

### Review the game move by move

![AQUA CHESS review screen with the move played, the best move and the game graph](docs/assets/review-en.png)

- Open a PGN file, paste the text or start with the sample game.
- Every move gets a grade: best, good, inaccuracy, mistake or blunder.
- Arrows compare the move played with the best one, and the panel shows how the line continues.
- Click the graph to jump to the moment the game turned.

### Retry your mistakes

![AQUA CHESS exercise screen asking for a better move than the one played](docs/assets/mistakes-en.png)

The program goes back to the position before each mistake and asks for a better move. Your answer does not have to match the engine's: any move that holds the position is accepted.

### Practise against Stockfish

![Practice game against Stockfish in AQUA CHESS](docs/assets/train-en.png)

Pick a side and a level from 0 to 20. There are no hints during the game. When it ends, save the PGN or send the game straight to review.

### Install

There is no published installer for this version yet, so build the program from source. You need 64-bit Windows 10 or 11, [Git](https://git-scm.com/downloads) and [Python 3.12](https://www.python.org/downloads/).

```powershell
git clone https://github.com/Dirtymonkey777/AQUA-EXT.git
```

```powershell
cd AQUA-EXT\aqua-chess
```

```powershell
powershell -ExecutionPolicy Bypass -File build\build.ps1
```

The script installs the dependencies in an isolated folder, downloads the official Stockfish 17.1, runs the tests and creates `dist\AquaChess\AquaChess.exe`, plus a `.zip` that is ready to copy.

### FAQ

<details>
<summary><b>Where do I get the PGN of my games?</b></summary><br>

Sites such as Chess.com and Lichess let you download the PGN once a game is over. Look for the share or export option on the game's page.
</details>

<details>
<summary><b>Can I analyse a game in progress?</b></summary><br>

No. The program only opens games with a final result, and it does not read the screen or other programs.
</details>

<details>
<summary><b>How are moves graded?</b></summary><br>

By the winning chances the move gave away, in percentage points: 10 or more is an inaccuracy, 20 a mistake and 30 a blunder. Evaluations are converted to chances with the curve published by Lichess. More time per position makes the analysis more accurate.
</details>

<details>
<summary><b>Does it work offline?</b></summary><br>

Yes. The internet is only used during installation, to download the dependencies and Stockfish.
</details>

### For developers

| Folder | Contents |
|---|---|
| [`aqua-chess/aquastudy/core`](aqua-chess/aquastudy/core) | PGN loading, move grading and the Stockfish connection |
| [`aqua-chess/aquastudy/ui`](aqua-chess/aquastudy/ui) | Qt interface (PySide6) |
| [`aqua-chess/tests`](aqua-chess/tests) | tests, including the real engine and the interface |
| [`docs`](docs) | project page |

Found a problem or have an idea? [Open an issue](https://github.com/Dirtymonkey777/AQUA-EXT/issues).

## License

[GPL v3](LICENSE). AQUA CHESS uses [Stockfish](https://stockfishchess.org), [python-chess](https://github.com/niklasf/python-chess) and [Qt](https://www.qt.io/qt-for-python). See [third-party components](aqua-chess/LICENSES/THIRD_PARTY.md).
