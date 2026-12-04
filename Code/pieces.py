#pieces.py

"""
    In pieces.py, we have all the pieces and their functionality
        pieces have many different attributes but they all initally extend from the original piece class
        pieces get a list of valid moves, and the move function will perform the movement as long as the move is in the list that get_valid_moves returns
        pieces with special functionaility (like pawns and kings and rooks with promotion and castling) get their own specific methods exclusive to themselves

    Author - Phoenix Brehm
    Created - 10/28/26
    Last Updated - 12/3/26
"""

from board import Board
from typing import Literal
class Piece:
    def __init__(self, color: str, startPos: tuple, board: Board):
        """generic piece generation"""


        self.color = color
        self.position = startPos
        self.board = board
        self.pointVal = -1
        self.board.board[startPos[0]][startPos[1]] = self
        self.directions = []  # this can be used to mutate the movement capabilities of pieces
        self.attackDir = self.directions.copy()
        self.sliding = False #used for pieces that move along an axis until end
        self.is_capturable = True



    def getColor(self):
        """color get method"""
        return self.color
    def getPos(self):
        """position get method"""
        return self.position
    def get_valid_moves(self):
        """get a list of valid moves for the piece"""
        validMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions: #reads directions
            r, c = row + dr, col + dc #checks and moves in direction
            while(0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()): #check bounds
                piece = self.board.getPiece((r,c)) #get piece
                if piece is None: #if empty square
                    validMoves.add((r,c))
                else:
                    if piece.getColor() != self.getColor() and piece.capturable():
                        validMoves.add((r,c))
                    break
                if not self.sliding: #if not a sliding piece (king, knight, pawn ect)
                    break
                r += dr #iterate the slide
                c += dc
        for move in validMoves.copy():
            if self.does_move_leave_king_in_check(move): #remove all moves that leave the king in check
                validMoves.remove(move)
        return validMoves
    def move(self, newPos):
        """overwrights the piece that is being moved onto and has the old one as none"""
        if newPos in self.get_valid_moves():
            self.board.board[self.position[0]][self.position[1]] = None
            self.position = newPos
            oldPiece = self.board.board[newPos[0]][newPos[1]]
            self.board.board[newPos[0]][newPos[1]] = self
            if isinstance(oldPiece, TrojanHorse): #used for the trojan horse piece which will leave a pawn
                oldPiece.on_captured(self, newPos)
                return newPos, None
            return newPos, oldPiece
        return -1, None
        #return new position
    def get_attack_squares(self): #used because in example of a pinned bishop, it can still block spaces of opposing king
        """sometimes the same as valid moves minus the leave in check check and different for pawns"""
        attacked = set()
        row, col = self.position
        for dr, dc in self.attackDir:
            r, c = row + dr, col + dc
            while (0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                attacked.add((r, c))
                if self.board.getPiece((r, c)) is not None: #stop at first occupied square regardless of color owner
                    break
                if not self.sliding:
                    break
                r += dr
                c += dc
        return attacked
    def does_move_leave_king_in_check(self, newPos: tuple):
        """check if a move leaves the king in check by looking at the board if the theoretical move is made"""
        old_pos = self.getPos()
        movedSquare = self.board.getPiece(newPos)
        self.board.board[old_pos[0]][old_pos[1]] = None
        self.position = newPos
        self.board.board[newPos[0]][newPos[1]] = self

        in_check = self.board.is_color_in_check(self.getColor())

        self.board.board[newPos[0]][newPos[1]] = movedSquare
        self.board.board[old_pos[0]][old_pos[1]] = self
        self.position = old_pos
        return in_check
    def capturable(self):
        """get method for capturable variable (used for wall piece)"""
        return self.is_capturable

    
class Pawn(Piece):
    def __init__(self, color, startPos, board):
        """pawn specific init, such as point value and first turn, turn number for first turn, and if the first move was a double move"""
        super().__init__(color, startPos, board)
        self.pointVal = 1
        self.firstMove = True
        self.firstMoveTurnNo = -1
        self.firstMoveDoubleMove = False
        if self.color == "white":
            self.directions = [
                    (-1, 0) #up
                    ] # need to multiply by -1 if black (pawns move down internally instead)
            self.attackDir = [(-1, -1), (-1, 1)]
        else:
            self.directions = [
                    (1, 0) #down
            ]
            self.attackDir = [(1, -1), (1, 1)]
    def get_valid_moves(self):
        """get valid moves for a pawn"""
        validMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions:
            r, c = row + dr, col + dc
            while(0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is None:
                    validMoves.add((r,c))
                """else:
                    if piece.getColor() != self.getColor():
                        validMoves.add((r,c))
                    break""" # not for a pawn
                doubleMove = r+dr
                if(0 <= doubleMove < self.board.getRow()): #check the double move
                    if self.firstMove and self.board.getPiece((doubleMove,c)) is None and self.board.getPiece((r,c)) is None:
                        validMoves.add((doubleMove,c))
                if not self.sliding:
                    break
                r += dr
                c += dc
        attackSquares = self.get_attack_squares()
        leftPiece = None
        rightPiece = None
        if col > 0:
            leftPiece = self.board.getPiece((row, col - 1))
        if col < self.board.getCol() - 1:
            rightPiece = self.board.getPiece((row, col + 1))

        
        for square in attackSquares: #check attack squares for enpassent

            if(self.board.getPiece(square) is not None):
                if(self.board.getPiece(square).getColor() != self.getColor() and self.board.getPiece(square).capturable()):
                    validMoves.add(square)
                continue
            if square[1] < self.position[1]: #left attack check for passent
                if(isinstance(leftPiece, Pawn) and leftPiece.firstMoveTurnNo == self.board.get_turn_count()-1 and leftPiece.getColor() != self.getColor() and leftPiece.firstMoveDoubleMove and leftPiece.capturable()):
                    validMoves.add(square)
            elif square[1] > self.position[1]: #right attack check for passent
                if(isinstance(rightPiece, Pawn) and rightPiece.firstMoveTurnNo == self.board.get_turn_count()-1 and rightPiece.getColor() != self.getColor() and rightPiece.firstMoveDoubleMove and rightPiece.capturable()):
                    validMoves.add(square)
        for move in validMoves.copy():
            if self.does_move_leave_king_in_check(move):
                validMoves.remove(move)
        return validMoves
    def move(self, newPos):
        """move a pawn"""
        oldPos = self.position
        move, takenpiece = super().move(newPos)
        if move == -1:
            return -1, None
        if self.firstMove:
            if abs(oldPos[0] - newPos[0]) == 2:
                self.firstMoveDoubleMove = True
            self.firstMove = False
            self.firstMoveTurnNo = self.board.get_turn_count()
        if takenpiece is None and oldPos[1] != newPos[1]: #this means we did en passent
            takenpiece = self.board.getPiece((self.position[0]-self.attackDir[0][0], self.position[1])) #go back/fwd to the peice that we moved behind since self.pos is already updated
            self.board.removePiece(takenpiece.position)
        #promotion is not done here; the caller checks can_promote() and then calls promotion(choice)
        return move, takenpiece
    def can_promote(self):
        """checks if we can promote"""
        last_row = self.board.getRow() - 1 if self.getColor() == "black" else 0
        return self.position[0] == last_row
    def promotion(self, choice: str):
        """promote a pawn"""
        choices = {
            "bishop": Bishop,
            "knight": Knight,
            "rook": Rook,
            "queen": Queen
        }
        if choice not in choices:
            raise ValueError(f"Invalid promotion choice: {choice}")
        newPiece = choices[choice](self.color, self.position, self.board) #due to our init we will automatically replace our pawn
        return newPiece
    def does_move_leave_king_in_check(self, newPos: tuple):
        """check if a move leaves king in check, either regular or enpassent"""
        old_pos = self.getPos()
        movedSquare = self.board.getPiece(newPos)
        if movedSquare is None and old_pos[1] != newPos[1]:
            self.board.board[old_pos[0]][old_pos[1]] = None
            self.position = newPos
            self.board.board[newPos[0]][newPos[1]] = self
            takenpiece = self.board.board[self.position[0]-self.attackDir[0][0]][self.position[1]]
            self.board.board[self.position[0]-self.attackDir[0][0]][self.position[1]] = None #takenpiece has enpassent piece

            in_check = self.board.is_color_in_check(self.getColor())

            self.board.board[newPos[0]][newPos[1]] = movedSquare
            self.board.board[old_pos[0]][old_pos[1]] = self
            self.board.board[self.position[0]-self.attackDir[0][0]][self.position[1]] = takenpiece
            self.position = old_pos
        else:
            self.board.board[old_pos[0]][old_pos[1]] = None
            self.position = newPos
            self.board.board[newPos[0]][newPos[1]] = self

            in_check = self.board.is_color_in_check(self.getColor())

            self.board.board[newPos[0]][newPos[1]] = movedSquare
            self.board.board[old_pos[0]][old_pos[1]] = self
            self.position = old_pos
        return in_check
        

class Bishop(Piece):
    def __init__(self, color, startPos, board):
        """init a bishop with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = 3
        self.directions = [
                    (-1, -1), #upleft
                    (-1, 1), #upright
                    (1, -1), #downleft
                    (1, 1) #downright
                    ]
        self.sliding = True
        self.attackDir = self.directions.copy()



class Knight(Piece):
    def __init__(self, color, startPos, board):
        """init a knight with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = 3
        self.directions = [
                    (-2, -1), (-2, 1), #up 2
                    (-1, -2), (-1, 2), #up 1
                    (1, -2), (1, 2), #down 1
                    (2, -1), (2, 1) #downright
                    ]
        self.sliding = False
        self.attackDir = self.directions.copy()

class Rook(Piece):
    def __init__(self, color, startPos, board):
        """init a rook with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = 5
        self.hasMoved = False #if rook moves then set to true permanent (variable used for king's castling)
        self.directions = [
                    (-1, 0), #up
                    (1, 0), #down
                    (0, -1), #left
                    (0, 1) #right
                    ]
        self.sliding = True
        self.attackDir = self.directions.copy()
    def move(self, newPos):
        """move is upadted to set hasmoved to true for sake of castling"""
        move, takenpiece = super().move(newPos)
        if move != -1:
            self.hasMoved = True
        return move, takenpiece



class Queen(Piece):
    def __init__(self, color, startPos, board):
        """init a queen with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = 9
        self.directions = [
                    (-1, -1), #upleft
                    (-1, 1), #upright
                    (1, -1), #downleft
                    (1, 1), #downright
                    (-1, 0), #up
                    (1, 0), #down
                    (0, -1), #left
                    (0, 1) #right
                    ]
        self.sliding = True
        self.attackDir = self.directions.copy()

class King(Piece):
    def __init__(self, color, startPos, board):
        """init a king with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = float("inf")
        self.hasMoved = False #if king moves set to true (permanent), while in check do not allow, and do not allow a castle that would cross a check
        self.directions = [
                    (-1, -1), #upleft
                    (-1, 1), #upright
                    (1, -1), #downleft
                    (1, 1), #downright
                    (-1, 0), #up
                    (1, 0), #down
                    (0, -1), #left
                    (0, 1) #right
                    ]
        self.sliding = False
        self.attackDir = self.directions.copy()




    def can_castle_with_rook_in_col(self, rookCol, left_right: Literal[-1, 1]):
        """check if a king can castle with a specific rook (either the left or right)"""
        row, col = self.getPos()
        if self.hasMoved:
            return False
        rook = self.board.getPiece((row, rookCol))
        if not isinstance(rook, Rook):
            return False
        if (rook.getColor() != self.getColor() or rook.hasMoved):
            return False
        for c in range(col + left_right, rookCol, left_right): #checks squares between king and rook must be empty
            if not self.board.empty((row, c)):
                return False

        if self.board.is_color_in_check(self.getColor()):
            return False
        all_enemy_attacks = set()
        for r in range(self.board.getRow()):
            for c in range(self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is not None and piece.getColor() != self.getColor():
                    all_enemy_attacks.update(piece.get_attack_squares())
        for step in range(1, 3): #checks that the king does not move through check
            if (row, col+(step*left_right)) in all_enemy_attacks:
                return False
        return True



    
    def get_valid_moves(self):
        """remove all moves that put king in check"""
        moves = super().get_valid_moves()
        all_enemy_attacks = set()
        for r in range(self.board.getRow()):
            for c in range(self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is not None and piece.getColor() != self.getColor():
                    all_enemy_attacks.update(piece.get_attack_squares())
        for elem in all_enemy_attacks:
            if elem in moves:
                moves.remove(elem)
        rooksPos = []
        for r in range(self.board.getRow()):
            for c in range(self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if isinstance(piece, Rook) and piece.getColor() == self.getColor():
                    rooksPos.append(piece.getPos())
        for elem in rooksPos:
            l_or_r = 0
            if elem[1] > self.getPos()[1]:
                l_or_r = 1
            elif elem[1] < self.getPos()[1]:
                l_or_r = -1
            if self.can_castle_with_rook_in_col(elem[1], l_or_r):
                moves.add((self.getPos()[0], self.getPos()[1]+(2*l_or_r)))
        return moves
        
    def move(self, newPos):
        """move king and move rook as well if castling"""
        old_row, old_col = self.getPos()
        is_castling = False
        if newPos[0] == old_row and abs(newPos[1] - old_col) == 2:
            is_castling = True
        move, takenpiece = super().move(newPos)
        if move == -1:
            return -1, None
        self.hasMoved = True



        if is_castling:
            rook_old_col = None
            if newPos[1] > old_col:
                for c in range(old_col+1, self.board.getCol()):
                    piece = self.board.getPiece((old_row, c))
                    if isinstance(piece, Rook) and not piece.hasMoved:
                        rook_old_col = c #if there are multiple rooks in a row, we castle with the first rook at least 2 spaces away and has not moved
                        break
                rook_new_col = old_col + 1
            else:
                for c in range(old_col-1, -1, -1):
                    piece = self.board.getPiece((old_row, c))
                    if isinstance(piece, Rook) and not piece.hasMoved:
                        rook_old_col = c #if there are multiple rooks in a row, we castle with the first rook at least 2 spaces away and has not moved
                        break
                rook_new_col = old_col - 1
            if rook_old_col is not None:
                rook = self.board.getPiece((old_row, rook_old_col))
                if rook:
                    self.board.board[old_row][rook_old_col] = None
                    rook.position = (old_row, rook_new_col)
                    self.board.board[old_row][rook_new_col] = rook
                    rook.hasMoved = True
        return move, takenpiece


class Wall(Piece): # a piece that cannot move nor can be taken
    def __init__(self, color, startPos, board):
        """init a wall with updated directions (none) and pointval and not capturable"""
        super().__init__(color, startPos, board)
        self.attackDir = []
        self.directions = []
        self.sliding = False
        self.pointVal = 2
        self.is_capturable = False
class Checkers(Piece):
    def __init__(self, color, startPos, board):
        """init a checkers piece with updated directions and pointval"""
        super().__init__(color, startPos, board)
        self.pointVal = 2
        self.sliding = False
        if self.color == "white":
            self.directions = [
                    (-1, -1), #up left
                    (-1, 1)
                    ]
            self.attackDir = [(-1, -1), (-1, 1)]
        else:
            self.directions = [
                    (1, -1), #down
                    (1, 1)
            ]
            self.attackDir = [(1, -1), (1, 1)]
            
        #attack dir checks if something is in attack range
    def get_valid_moves(self):
        """checks valid moves for a checker"""
        capture_moves = self.get_capture_moves()
        if capture_moves:
            return capture_moves #force captures if the piece can and player wants to move the piece
        validMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions:
            r, c = row + dr, col + dc
            while(0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is None:
                    validMoves.add((r,c))
                if not self.sliding:
                    break
                r += dr
                c += dc
        for move in validMoves.copy():
            if self.does_move_leave_king_in_check(move):
                validMoves.remove(move)
        return validMoves

    def get_capture_moves(self):
        """if we see a move for capture we have to"""
        captureMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions:
            opponentPos = (row + dr, col + dc)
            landingPos = (row + 2*dr, col + 2*dc)
            if not (0 <= landingPos[0] < self.board.getRow()
                    and 0 <= landingPos[1] < self.board.getCol()):
                continue
            opponent = self.board.getPiece(opponentPos)
            if (opponent is not None and opponent.getColor() != self.getColor() and opponent.capturable() and self.board.getPiece(landingPos) is None):
                captureMoves.add(landingPos)
        for move in captureMoves.copy():
            if self.does_move_leave_king_in_check(move):
                captureMoves.remove(move)
        return captureMoves

    def move(self, newPos):
        """remove the jumped over piece"""
        oldPos = self.getPos()
        move, takenPiece = super().move(newPos)
        if move == -1:
            return -1, None
        self.just_jumped = abs(newPos[0] - oldPos[0]) == 2
        if self.just_jumped:
            capturedPos = ((oldPos[0] + newPos[0]) // 2, (oldPos[1] + newPos[1]) // 2)
            jumpedPiece = self.board.getPiece(capturedPos)
            if isinstance(jumpedPiece, TrojanHorse):
                self.board.removePiece(capturedPos)
                jumpedPiece.on_captured(self, newPos)
                self.just_jumped = False
                return move, None
            takenPiece = self.board.removePiece(capturedPos)
        #multijumps and promotion are not done here: after each move the caller checks
        #get_followup_jumps(), and calls finish_turn() once the player is done jumping
        return move, takenPiece

    def get_followup_jumps(self):
        """jumps that can continue a multijump; only possible if the last move was a jump"""
        if not getattr(self, "just_jumped", False):
            return set()
        return self.get_capture_moves()

    def finish_turn(self):
        """ends this checker's move, promoting it if it reached the last row. Returns the piece now on the square"""
        self.just_jumped = False
        last_row = self.board.getRow() - 1 if self.getColor() == "black" else 0
        if self.position[0] == last_row and not isinstance(self, KingChecker):
            return self.promotion()
        return self

    def does_move_leave_king_in_check(self, newPos: tuple):
        """performs move to see if king is left in check, needs to remove the piece inbetween if it is a jump"""
        old_pos = self.getPos()
        movedSquare = self.board.getPiece(newPos)
        capturedPiece = None
        capturedPos = None
        if abs(newPos[0] - old_pos[0]) == 2:
            capturedPos = ((old_pos[0] + newPos[0]) // 2, (old_pos[1] + newPos[1]) // 2)
            capturedPiece = self.board.getPiece(capturedPos)
        if capturedPos is not None:
            self.board.setPiece(capturedPos, None)
        self.board.board[old_pos[0]][old_pos[1]] = None
        self.position = newPos
        self.board.board[newPos[0]][newPos[1]] = self

        in_check = self.board.is_color_in_check(self.getColor())

        self.board.board[newPos[0]][newPos[1]] = movedSquare
        self.board.board[old_pos[0]][old_pos[1]] = self
        self.position = old_pos
        if capturedPos is not None:
            self.board.setPiece(capturedPos, capturedPiece)
        return in_check
    def promotion(self):
        """promote the checker to a king checker"""
        newPiece = KingChecker(self.color, self.position, self.board) #due to our init we will automatically replace our pawn
        return newPiece
class KingChecker(Checkers):
    def __init__(self, color, startPos, board):
        """init a king checker which extends a checker peice adds updated directions"""
        super().__init__(color, startPos, board)
        self.pointVal = 4
        self.directions = [
                    (-1, -1),
                    (-1, 1),
                    (1, -1),
                    (1, 1)
                    ]
        self.attackDir = self.directions.copy()
class Prince(Pawn):
    def __init__(self, color, startPos, board):
        """inits prince as a move expensive pawn"""
        super().__init__(color, startPos, board)
        self.pointVal = 3
        self.pending_promotion = False
    def move(self, newPos):
        """when a prince takes a piece it upgrades"""
        movePos, taken = super().move(newPos)
        if taken is not None and movePos != -1:
            self.pending_promotion = True
        return movePos, taken
    def can_promote(self):
        """boolean on if a peice can promote or not"""
        return self.pending_promotion or super().can_promote()
    def promotion(self, choice: str):
        """pawn promotion choice but no queen as an option"""
        choices = {
            "bishop": Bishop,
            "knight": Knight,
            "rook": Rook,
        }
        if choice not in choices:
            raise ValueError(f"Invalid promotion choice: {choice}")
        newPiece = choices[choice](self.color, self.position, self.board) #due to our init we will automatically replace our pawn
        return newPiece
class HorseQueen(Queen):
    def __init__(self, color, startPos, board):
        """init horsequeen (moves like a queen and knight hybrid)"""
        super().__init__(color, startPos, board)
        self.pointVal = 14
        self.knightDirections = [(-2, -1), (-2, 1), #up 2
                            (-1, -2), (-1, 2), #up 1
                            (1, -2), (1, 2), #down 1
                            (2, -1), (2, 1)] #down 2
        self.directions.extend(self.knightDirections)
        self.attackDir = self.directions.copy()
    def get_valid_moves(self):
        """return valid moves for horse queen if a knight move stop early so we don't keep sliding"""
        validMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions:
            r, c = row + dr, col + dc
            isKnightMove = (dr, dc) in self.knightDirections
            while(0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is None:
                    validMoves.add((r,c))
                else:
                    if piece.getColor() != self.getColor() and piece.capturable():
                        validMoves.add((r,c))
                    break
                if isKnightMove:
                    break
                r += dr
                c += dc
        for move in validMoves.copy():
            if self.does_move_leave_king_in_check(move):
                validMoves.remove(move)
        return validMoves
    def get_attack_squares(self): #used because in example of a pinned bishop, it can still block spaces of opposing king
        """get squares the horse queen is attacking and stop early if a knight move"""
        attacked = set()
        row, col = self.position
        for dr, dc in self.attackDir:
            r, c = row + dr, col + dc
            isKnightMove = (dr, dc) in self.knightDirections
            while (0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                attacked.add((r, c))
                if self.board.getPiece((r, c)) is not None or isKnightMove: #stop at first occupied square regardless of color owner (stops sliding on knight moves)
                    break
                r += dr
                c += dc
        return attacked

class ImmortalSnail(Queen):
    def __init__(self, color, startPos, board):
        """inherits queen because it's easier than a king despite both moving in the same directions"""
        super().__init__(color, startPos, board)
        self.sliding = False #removes ability to slide (ironic for a snail)
        self.pointVal = 4

    def get_valid_moves(self): 
        """get valid moves (moves like a king but can only take the king)"""
        validMoves = set()
        row, col = self.getPos()
        for dr, dc in self.directions:
            r, c = row + dr, col + dc
            while(0 <= r < self.board.getRow() and 0 <= c < self.board.getCol()):
                piece = self.board.getPiece((r,c))
                if piece is None:
                    validMoves.add((r,c))
                else:
                    if piece.getColor() != self.getColor() and piece.capturable() and isinstance(piece, King): #updated to only be able to capture the king
                        validMoves.add((r,c))
                    break
                if not self.sliding:
                    break
                r += dr
                c += dc
        for move in validMoves.copy():
            if self.does_move_leave_king_in_check(move):
                validMoves.remove(move)
        return validMoves

class TrojanHorse(Knight):
    def __init__(self, color, startPos, board):
        """works like a knight"""
        super().__init__(color, startPos, board)
        self.pointVal = 6
    def on_captured(self, capturer, pos):
        """if it is captured, capture the capturer by replacing it by a pawn"""
        cap_row, cap_col = capturer.getPos()
        if (0 <= cap_row < self.board.getRow() and 0 <= cap_col < self.board.getCol() and self.board.getPiece((cap_row, cap_col)) is capturer):
            self.board.board[cap_row][cap_col] = None
        p = Pawn(self.color, pos, self.board)
        p.firstMove = False