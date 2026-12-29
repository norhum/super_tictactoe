import unittest
from unittest.mock import patch

from ai import MonteCarloAI
from engine import SuperTicTacToe


class GameTests(unittest.TestCase):
    def test_only_players_can_win_a_line(self):
        lines = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
                 (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
        for line in lines:
            for mark in " XOD":
                with self.subTest(line=line, mark=mark):
                    game = SuperTicTacToe()
                    game.meta_board[list(line)] = mark
                    self.assertEqual(game.check_win(), mark in ("X", "O"))

    def test_candidates_send_opponent_to_the_played_cell(self):
        bot = MonteCarloAI(iter=1)
        bot.board[0].play("O", 1)
        bot.next_board = 1
        replies = {}

        def record(game, player):
            cell = list(game.board[1].board).index(player)
            replies[cell] = game.next_board
            return "Draw"

        with patch.object(MonteCarloAI, "_simulate_game", record):
            bot.get_best_move("X")
        self.assertEqual(replies, {i: i for i in range(9)})
        self.assertEqual(bot.next_board, 1)
        self.assertTrue(all(bot.board[1].board == " "))

    def test_closing_a_board_allows_free_choice_when_sent_back(self):
        for initial, result in [(" XX      ", "X"), (" OXXOOOXX", "D")]:
            with self.subTest(result=result):
                bot = MonteCarloAI(iter=1)
                bot.board[0].board[:] = list(initial)
                bot.next_board = 0
                states = []

                def record(game, player):
                    if game.board[0][0] == player:
                        states.append((game.meta_board[0], game.next_board))
                    return "Draw"

                with patch.object(MonteCarloAI, "_simulate_game", record):
                    bot.get_best_move("X")
                self.assertEqual(states, [(result, -1)])
                self.assertEqual(bot.meta_board[0], " ")


if __name__ == "__main__":
    unittest.main()
