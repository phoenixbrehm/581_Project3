from board import Board
from pieces import *
from front import game
import random

# global variable definitions, feel free to edit
PIECE_COST = {Pawn: 1, Rook: 5, Knight: 3, Bishop: 3, Queen: 9}
BUDGET_MIN, BUDGET_MAX = 8, 39
RANKS = 2 

def create_budget(low=BUDGET_MIN, high=BUDGET_MAX):
    return random.randint(low, high)

class Shop:
    def __init__(self, board, budget):
        self.board = board
        self.budget = {"white": budget, "black": budget}

    def home_rows(self, color):
        rows = self.board.getRow()
        return range(rows - RANKS, rows) if color == "white" else range(RANKS)

    def has_king(self, color):
        for r in range(self.board.getRow()):
            for c in range(self.board.getCol()):
                piece = self.board.getPiece((r, c))
                if isinstance(piece, King) and piece.getColor() == color:
                    return True
        return False

    def purchase_validation(self, color, piece_class, pos):
        if not self.board.in_bounds(pos):
            return "off the board"
        if pos[0] not in self.home_rows(color):
            return f"must place in your first {RANKS} ranks"
        if not self.board.empty(pos):
            return "space occupied"
        if piece_class is King:
            return "king already placed" if self.has_king(color) else None
        if piece_class not in PIECE_COST:
            return "not for sale"
        if PIECE_COST[piece_class] > self.budget[color]:
            return "not enough points"
        return None

    def buy(self, color, piece_class, pos):
        reason = self.purchase_validation(color, piece_class, pos)
        if reason:
            return False, reason
        piece_class(color, pos, self.board)
        if piece_class is not King:
            self.budget[color] -= PIECE_COST[piece_class]
        return True, "$$$"

    def is_ready(self, color):
        return self.has_king(color)

def setup_normal_board(board):
    back_row = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
    for col, piece_class in enumerate(back_row):
        piece_class("black", (0, col), board)
        piece_class("white", (7, col), board)
    for col in range(8):
        Pawn("black", (1, col), board)
        Pawn("white", (6, col), board)

def run_shop(board, budget):
    shop = Shop(board, budget)
    names = {"pawn": Pawn, "rook": Rook, "knight": Knight, "bishop": Bishop, "queen": Queen, "king": King}
    for color in ("white", "black"):
        print(f"\n{color}'s turn to shop. Commands: buy <piece> <row> <col> | done")
        while True:
            board.printBoard()
            print(f"{color}: {shop.budget[color]} points left")
            parts = input("> ").split()
            if not parts:
                continue
            if parts[0] == "done":
                if shop.is_ready(color):
                    break
                print("You must place a king first")
            elif parts[0] == "buy" and len(parts) == 4 and parts[1] in names:
                try:
                    pos = (int(parts[2]), int(parts[3]))
                except ValueError:
                    print("row and col must be numbers")
                    continue
                piece_class = names[parts[1]]
                reason = shop.purchase_validation(color, piece_class, pos)
                if reason:
                    print(reason)
                    continue
                cost = PIECE_COST.get(piece_class, 0)
                if input(f"Place {parts[1]} at {pos} for {cost} points? (y/n) ").strip().lower() == "y":
                    print(shop.buy(color, piece_class, pos)[1])
                else:
                    print("cancelled")
            else:
                print("unrecognized command")

def main():
    board = Board(8, 8)
    run_shop(board, create_budget())
    game(board)
main()