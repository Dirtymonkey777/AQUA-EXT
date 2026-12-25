"""Interface texts in Portuguese and English."""
from __future__ import annotations

LANGUAGES = {"pt": "Português", "en": "English"}
_current = "pt"

_TEXTS: dict[str, tuple[str, str]] = {
    # navigation
    "nav_review": ("Revisar partida", "Review game"),
    "nav_mistakes": ("Refazer erros", "Retry mistakes"),
    "nav_train": ("Treinar", "Practice"),
    "language": ("Idioma", "Language"),
    "language_restart": ("O idioma muda na próxima vez que você abrir o programa.",
                         "The language changes the next time you open the program."),
    # review
    "open_pgn": ("Abrir PGN…", "Open PGN…"),
    "paste_pgn": ("Colar PGN", "Paste PGN"),
    "sample": ("Partida de exemplo", "Sample game"),
    "analyse": ("Analisar", "Analyse"),
    "cancel": ("Cancelar", "Cancel"),
    "time_per_move": ("{s} s por posição", "{s} s per position"),
    "pick_game": ("Escolha a partida", "Choose a game"),
    "no_game": ("Abra o PGN de uma partida encerrada para começar.", "Open the PGN of a finished game to start."),
    "not_analysed": ("Partida carregada. Clique em Analisar.", "Game loaded. Click Analyse."),
    "analysing": ("Analisando {done}/{total}…", "Analysing {done}/{total}…"),
    "white": ("Brancas", "White"),
    "black": ("Pretas", "Black"),
    "both": ("Os dois lados", "Both sides"),
    "played": ("Jogado: {san}", "Played: {san}"),
    "best_was": ("Melhor: {san}", "Best: {san}"),
    "line": ("Linha: {line}", "Line: {line}"),
    "chances_lost": ("Chances perdidas: {loss} pontos", "Winning chances lost: {loss} points"),
    "evaluation": ("Avaliação: {before} → {after}", "Evaluation: {before} → {after}"),
    "start_position": ("Posição inicial", "Starting position"),
    # labels
    "best": ("Melhor", "Best"),
    "good": ("Bom", "Good"),
    "inaccuracy": ("Imprecisão", "Inaccuracy"),
    "mistake": ("Erro", "Mistake"),
    "blunder": ("Erro grave", "Blunder"),
    # mistakes
    "mistakes_empty": ("Analise uma partida primeiro. Os erros dela viram exercícios aqui.",
                       "Analyse a game first. Its mistakes become exercises here."),
    "mistakes_none": ("Nenhum erro para refazer deste lado.", "No mistakes to retry on this side."),
    "exercise": ("Exercício {n} de {total}", "Exercise {n} of {total}"),
    "exercise_prompt": ("{side} jogam. Na partida foi {move} ({label}). Encontre um lance melhor.",
                        "{side} to move. The game went {move} ({label}). Find a better move."),
    "checking": ("Conferindo…", "Checking…"),
    "correct": ("Isso! {san} mantém a posição.", "Yes! {san} holds the position."),
    "correct_best": ("Perfeito! {san} é o melhor lance.", "Perfect! {san} is the best move."),
    "wrong": ("{san} perde {loss} pontos de chance. Tente outro lance.",
              "{san} gives up {loss} points of winning chances. Try another move."),
    "show_answer": ("Ver resposta", "Show answer"),
    "answer": ("Resposta: {line}", "Answer: {line}"),
    "previous": ("Anterior", "Previous"),
    "next": ("Próximo", "Next"),
    # practice
    "you_play": ("Você joga de", "You play"),
    "level": ("Nível da engine: {n}", "Engine level: {n}"),
    "new_game": ("Nova partida", "New game"),
    "undo": ("Voltar lance", "Take back"),
    "resign": ("Desistir", "Resign"),
    "save_pgn": ("Salvar PGN…", "Save PGN…"),
    "review_this": ("Revisar esta partida", "Review this game"),
    "train_idle": ("Escolha a cor e o nível e comece uma partida contra o Stockfish.",
                   "Pick a side and a level, then start a game against Stockfish."),
    "your_turn": ("Sua vez.", "Your turn."),
    "engine_turn": ("O Stockfish está pensando…", "Stockfish is thinking…"),
    "game_over": ("Fim de jogo: {result}", "Game over: {result}"),
    "promotion": ("Promover a", "Promote to"),
    "queen": ("Dama", "Queen"), "rook": ("Torre", "Rook"), "bishop": ("Bispo", "Bishop"), "knight": ("Cavalo", "Knight"),
    # errors
    "error": ("Erro", "Error"),
    "pgn_invalid": ("O PGN tem um lance ou uma marcação inválida.", "The PGN has an invalid move or tag."),
    "pgn_empty": ("Nenhuma partida com lances foi encontrada.", "No game with moves was found."),
    "pgn_unfinished": ("Esta partida ainda não terminou. O AQUA CHESS só analisa partidas encerradas.",
                       "This game is not finished. AQUA CHESS only analyses finished games."),
    "file_error": ("Não foi possível acessar o arquivo.", "The file could not be accessed."),
    "engine_missing": ("Stockfish não encontrado. Rode build\\get_stockfish.ps1 -Dest engines e abra o programa de novo.",
                       "Stockfish not found. Run build\\get_stockfish.ps1 -Dest engines and open the program again."),
    "engine_failed": ("A engine falhou: {detail}", "The engine failed: {detail}"),
}


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else "en"


def language() -> str:
    return _current


def tr(key: str, **values) -> str:
    text = _TEXTS[key][0 if _current == "pt" else 1]
    return text.format(**values) if values else text
