import random
from pieces import *

# global variable definitions, feel free to edit
PIECE_COST = {
    Pawn: 1, 
    Rook: 5, 
    Knight: 3, 
    Bishop: 3, 
    Queen: 9,
    Wall: 2,
    Checkers: 2,
    Prince: 7,
    HorseQueen: 8,
    ImmortalSnail: 4,
    TrojanHorse: 6
    }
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