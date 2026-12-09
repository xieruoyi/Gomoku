# Gomoku

Play Gomoku against a computer opponent in your terminal. You play White (`w`) on an 8 × 8 board. The computer plays Black (`b`) and moves first.

## Demo

![Animated self-play game showing White block winning moves before Black creates a double threat](docs/demo.gif)

Both sides use the same engine in this replay. The green outline marks the latest move, and red rings mark squares that would complete five. Watch White block several immediate wins before Black creates two winning squares in one turn.

## Play

With Python 3 installed, run this from the project directory. The game uses only the Python standard library.

```sh
python3 gomoku.py
```

Enter the **row** and **column** when prompted. Both start at `0` and end at `7`. Choose an empty square. Press `Ctrl+C` to quit.

Five or more consecutive stones of your color win horizontally, vertically, or diagonally, even when both ends are blocked. A full board with no winner is a draw.

## How the computer plays

Black opens in the center. After that, the engine takes an immediate win or blocks the opponent's winning square, including gaps inside a line. When neither side has an immediate win, it uses two-ply minimax. It tries a move, evaluates the opponent's strongest reply, and picks the move with the best worst-case score. The evaluation favors open runs and recognizes when a single move creates two winning squares that the opponent cannot both cover.

## Run the tests

```sh
python3 -m unittest -v
```
