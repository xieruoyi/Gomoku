import unittest
from unittest.mock import patch

import gomoku


class GomokuTests(unittest.TestCase):
    def test_exact_runs_in_both_directions(self):
        board = gomoku.make_empty_board(9)
        gomoku.put_seq_on_board(board, 3, 8, 1, -1, 3, gomoku.WHITE)
        self.assertEqual(gomoku.detect_rows(board, gomoku.WHITE, 3), (0, 1))
        self.assertEqual(gomoku.detect_row(board, gomoku.WHITE, 8, 3, 3, -1, 1), (0, 1))
        self.assertEqual(gomoku.detect_row(board, gomoku.WHITE, 4, 7, 2, 1, -1), (0, 0))

    def test_blocked_five_through_six_wins_in_every_direction(self):
        for y, x, dy, dx in ((1, 1, 0, 1), (1, 1, 1, 0), (1, 1, 1, 1), (1, 6, 1, -1)):
            for length in (5, 6):
                with self.subTest(direction=(dy, dx), length=length):
                    board = gomoku.make_empty_board(8)
                    gomoku.put_seq_on_board(board, y, x, dy, dx, length, gomoku.WHITE)
                    board[y - dy][x - dx] = gomoku.BLACK
                    board[y + length * dy][x + length * dx] = gomoku.BLACK
                    self.assertEqual(gomoku.is_win(board), "White won")
                    self.assertEqual(gomoku.score(board), -gomoku.MAX_SCORE)

    def test_draw_and_last_square_win(self):
        board = [
            [gomoku.BLACK if (x + 2 * y) % 4 < 2 else gomoku.WHITE for x in range(5)]
            for y in range(5)
        ]
        self.assertEqual(gomoku.is_win(board), "DRAW")
        self.assertEqual(gomoku.search_max(board), (-1, -1))
        board[0] = [gomoku.BLACK] * 4 + [gomoku.EMPTY]
        self.assertEqual(gomoku.is_win(board), gomoku.CONTINUE)
        self.assertEqual(gomoku.search_max(board), (0, 4))
        self.assertEqual(board[0][4], gomoku.EMPTY)
        board[0][4] = gomoku.BLACK
        self.assertEqual(gomoku.is_win(board), "Black won")

    def test_both_sides_block_a_gapped_four(self):
        for player, opponent in ((gomoku.BLACK, gomoku.WHITE), (gomoku.WHITE, gomoku.BLACK)):
            with self.subTest(player=player):
                board = gomoku.make_empty_board(8)
                for x in (1, 2, 4, 5):
                    board[3][x] = opponent
                self.assertEqual(gomoku.choose_move(board, player), (3, 3))
                self.assertEqual(board[3][3], gomoku.EMPTY)

    def test_winning_move_takes_priority_over_blocking(self):
        board = gomoku.make_empty_board(8)
        gomoku.put_seq_on_board(board, 0, 0, 0, 1, 4, gomoku.BLACK)
        gomoku.put_seq_on_board(board, 1, 0, 0, 1, 4, gomoku.WHITE)
        self.assertEqual(gomoku.choose_move(board, gomoku.BLACK), (0, 4))
        self.assertEqual(gomoku.choose_move(board, gomoku.WHITE), (1, 4))

    def test_reply_search_prevents_an_open_four(self):
        board = gomoku.make_empty_board(8)
        board[0][0] = gomoku.BLACK
        gomoku.put_seq_on_board(board, 4, 2, 0, 1, 3, gomoku.WHITE)
        original = [row[:] for row in board]
        self.assertIn(gomoku.choose_move(board, gomoku.BLACK), {(4, 1), (4, 5)})
        self.assertEqual(board, original)

    def test_search_creates_a_double_threat(self):
        board = gomoku.make_empty_board(8)
        gomoku.put_seq_on_board(board, 4, 2, 0, 1, 3, gomoku.BLACK)
        y, x = gomoku.choose_move(board, gomoku.BLACK)
        board[y][x] = gomoku.BLACK
        self.assertEqual(gomoku.detect_rows(board, gomoku.BLACK, 4), (1, 0))

    def test_invalid_input_is_retried(self):
        board = gomoku.make_empty_board(8)
        board[4][4] = gomoku.BLACK
        entries = ["oops", "-1", "0", "4", "4", "0", "0"]
        with patch("builtins.input", side_effect=entries), patch("builtins.print") as output:
            self.assertEqual(gomoku._read_move(board), (0, 0))
        self.assertEqual(output.call_count, 3)


if __name__ == "__main__":
    unittest.main()
