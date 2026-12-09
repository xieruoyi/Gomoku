"""Play freestyle Gomoku against a heuristic computer opponent."""

from itertools import groupby

EMPTY = " "
BLACK = "b"
WHITE = "w"
BOARD_SIZE = 8
WIN_LENGTH = 5
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))
MAX_SCORE = 100_000
CONTINUE = "Continue playing"


def make_empty_board(sz):
    return [[EMPTY] * sz for _ in range(sz)]


def is_empty(board):
    return all(stone == EMPTY for row in board for stone in row)


def _in_bounds(board, y, x):
    return 0 <= y < len(board) and 0 <= x < len(board[y])


def _is_free(board, y, x):
    return _in_bounds(board, y, x) and board[y][x] == EMPTY


def is_bounded(board, y_end, x_end, length, d_y, d_x):
    """Classify a run by the number of empty squares at its ends."""
    before = _is_free(board, y_end - length * d_y, x_end - length * d_x)
    after = _is_free(board, y_end + d_y, x_end + d_x)
    return ("CLOSED", "SEMIOPEN", "OPEN")[before + after]


def _line(board, y, x, d_y, d_x):
    while _in_bounds(board, y, x):
        yield board[y][x]
        y += d_y
        x += d_x


def _line_runs(board, y, x, d_y, d_x):
    offset = 0
    for stone, run in groupby(_line(board, y, x, d_y, d_x)):
        length = sum(1 for _ in run)
        offset += length
        if stone != EMPTY:
            y_end = y + (offset - 1) * d_y
            x_end = x + (offset - 1) * d_x
            y_before = y_end - length * d_y
            x_before = x_end - length * d_x
            if _in_bounds(board, y_before, x_before) and board[y_before][x_before] == stone:
                continue  # The scan started in the middle of this run.
            yield stone, length, is_bounded(board, y_end, x_end, length, d_y, d_x)


def _runs(board):
    for d_y, d_x in DIRECTIONS:
        for y, row in enumerate(board):
            for x in range(len(row)):
                if not _in_bounds(board, y - d_y, x - d_x):
                    yield from _line_runs(board, y, x, d_y, d_x)


def _count_runs(runs, col, length):
    open_count = semiopen_count = 0
    for stone, run_length, status in runs:
        if stone == col and run_length == length:
            open_count += status == "OPEN"
            semiopen_count += status == "SEMIOPEN"
    return open_count, semiopen_count


def detect_row(board, col, y_start, x_start, length, d_y, d_x):
    """Count open and semi-open runs of exactly length along one line."""
    if (d_y, d_x) == (0, 0):
        return 0, 0
    return _count_runs(_line_runs(board, y_start, x_start, d_y, d_x), col, length)


def detect_rows(board, col, length):
    """Count open and semi-open runs of exactly length across the board."""
    return _count_runs(_runs(board), col, length)


# Weights are from Black's perspective, with extra emphasis on White's threats.
RUN_WEIGHTS = {
    BLACK: {2: (1, 1), 3: (50, 10), 4: (500, 50)},
    WHITE: {2: (-1, -1), 3: (-100, -30), 4: (-10_000, -10_000)},
}


def score(board):
    """Evaluate a position from Black's perspective."""
    total = 0
    winners = set()
    for stone, length, status in _runs(board):
        if length >= WIN_LENGTH:
            winners.add(stone)
        elif length in RUN_WEIGHTS[stone] and status != "CLOSED":
            total += RUN_WEIGHTS[stone][length][status == "SEMIOPEN"]
    if BLACK in winners:
        return MAX_SCORE
    if WHITE in winners:
        return -MAX_SCORE
    return max(1 - MAX_SCORE, min(total, MAX_SCORE - 1))


def search_max(board):
    """Choose a legal Black move, or return (-1, -1) if the board is full."""
    best_move = (-1, -1)
    best_score = float("-inf")
    for y, row in enumerate(board):
        for x, stone in enumerate(row):
            if stone != EMPTY:
                continue
            row[x] = BLACK
            try:
                candidate_score = score(board)
            finally:
                row[x] = EMPTY
            if candidate_score == MAX_SCORE:
                return y, x
            if candidate_score >= best_score:
                best_score = candidate_score
                best_move = (y, x)
    return best_move


def is_win(board):
    """Return the winner, a draw, or the status of a game in progress."""
    winners = {stone for stone, length, _ in _runs(board) if length >= WIN_LENGTH}
    if BLACK in winners:
        return "Black won"
    if WHITE in winners:
        return "White won"
    if any(EMPTY in row for row in board):
        return CONTINUE
    return "DRAW"


def print_board(board):
    width = len(board[0])
    print("*" + "|".join(str(x % 10) for x in range(width)) + "*")
    for y, row in enumerate(board):
        print(f"{y % 10}" + "|".join(row) + "*")
    print("*" * (2 * width + 1))


def analysis(board):
    runs = list(_runs(board))
    for stone, name in ((BLACK, "Black"), (WHITE, "White")):
        print(f"{name} stones")
        for length in range(2, WIN_LENGTH + 1):
            open_count, semiopen_count = _count_runs(runs, stone, length)
            print(f"Open rows of length {length}: {open_count}")
            print(f"Semi-open rows of length {length}: {semiopen_count}")


def put_seq_on_board(board, y, x, d_y, d_x, length, col):
    for _ in range(length):
        board[y][x] = col
        y += d_y
        x += d_x


def _read_move(board):
    last_index = len(board) - 1
    while True:
        try:
            y = int(input("Row: "))
            x = int(input("Column: "))
        except ValueError:
            print("Enter whole numbers for the row and column.")
            continue
        if not _in_bounds(board, y, x):
            print(f"Row and column must be between 0 and {last_index}.")
        elif board[y][x] != EMPTY:
            print("That square is occupied.")
        else:
            return y, x


def play_gomoku(board_size):
    board = make_empty_board(board_size)
    if not board:
        return "DRAW"

    print("You are White (w). The computer plays Black (b) and goes first.")
    print_board(board)
    while True:
        if is_empty(board):
            y = x = board_size // 2
        else:
            y, x = search_max(board)
        board[y][x] = BLACK
        print(f"Computer move: ({y}, {x})")
        print_board(board)

        result = is_win(board)
        if result != CONTINUE:
            return result

        print("Your move:")
        y, x = _read_move(board)
        board[y][x] = WHITE
        print_board(board)

        result = is_win(board)
        if result != CONTINUE:
            return result


def main():
    try:
        print(play_gomoku(BOARD_SIZE))
    except (EOFError, KeyboardInterrupt):
        print("\nGame ended.")


if __name__ == "__main__":
    main()
