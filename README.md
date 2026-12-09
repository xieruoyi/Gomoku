# Gomoku

Play Gomoku against a computer opponent in your terminal. You play White (`w`) on an 8 × 8 board. The computer plays Black (`b`) and moves first.

## Demo

![Animated terminal game showing Black winning with five stones on a diagonal](docs/demo.gif)

## Play

With Python 3 installed, run this from the project directory. The game uses only the Python standard library.

```sh
python3 gomoku.py
```

Enter the **row** and **column** when prompted. Both start at `0` and end at `7`. Choose an empty square. Press `Ctrl+C` to quit.

Five or more consecutive stones of your color win horizontally, vertically, or diagonally, even when both ends are blocked. A full board with no winner is a draw.

## How the computer plays

Black opens in the center. On later turns, it tries each legal move and scores the resulting position. Immediate wins take priority. For other moves, the score rewards Black's open runs and penalizes White's threats, with extra weight on White's fours. The engine evaluates one move at a time.

## Run the tests

```sh
python3 -m unittest -v
```
