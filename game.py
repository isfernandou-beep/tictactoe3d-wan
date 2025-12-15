# game.py
from winlines import generate_winning_lines, SIZE

class Game3D:
    def __init__(self):
        self.size = SIZE
        self.board = [[[None for _ in range(self.size)]
                             for _ in range(self.size)]
                             for _ in range(self.size)]
        self.turn = "X"
        self.winner = None
        self.moves = 0
        self.winning_lines = generate_winning_lines(self.size)

    def play(self, x, y, z):
        if self.winner is not None:
            return False, "La partida ya terminó."

        if self.board[x][y][z] is not None:
            return False, "Esa celda ya está ocupada."

        self.board[x][y][z] = self.turn
        self.moves += 1

        if self.check_win(self.turn):
            self.winner = self.turn
            return True, f"Ganó {self.turn}"

        if self.moves == self.size ** 3:
            self.winner = "EMPATE"
            return True, "Empate"

        self.turn = "O" if self.turn == "X" else "X"
        return True, "OK"

    def check_win(self, player):
        for line in self.winning_lines:
            if all(self.board[x][y][z] == player for (x, y, z) in line):
                return True
        return False
