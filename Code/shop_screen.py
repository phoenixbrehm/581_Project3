import pygame
from pieces import *
from shop import Shop, PIECE_COST
from front import (make_board, load_pieces, draw_pieces, pos_to_sqr, sqr_to_pos, 
                   SQUARE, MARGIN, PIECE_SIZE, BOARD_ORGIN, SCREEN_SIZE, FPS, SELECT_COLOR, TEXT_COLOR)

# skeleton shop UI
SHOP_PIECES = [
    King, 
    Pawn, 
    Knight, 
    Bishop, 
    Rook, 
    Queen,
    Wall,
    Checkers,
    Prince,
    HorseQueen,
    ImmortalSnail,
    TrojanHorse
    ]
SLOT_W = 90
GHOST_ALPHA = 140
HOME_COLOR = (80, 160, 80, 90)          # tint on squares the player may place on
PALETTE_Y = MARGIN + SQUARE * 8         # the bottom margin strip
DONE_RECT = pygame.Rect(SCREEN_SIZE[0] - MARGIN - 100, PALETTE_Y + 8, 100, 44)


def palette_rect(i):
    return pygame.Rect(MARGIN + i * SLOT_W, PALETTE_Y + 6, SLOT_W - 6, 48)


def piece_key(piece_class, color):
    return f"{piece_class.__name__.lower()}_{color}"


def draw_palette(screen, font, imgs, color, shop, selected_class):
    for i, cls in enumerate(SHOP_PIECES):
        rect = palette_rect(i)
        affordable = cls is King or PIECE_COST[cls] <= shop.budget[color]
        pygame.draw.rect(screen, (90, 90, 90) if affordable else (50, 50, 50), rect, border_radius=6)
        if cls is selected_class:
            pygame.draw.rect(screen, SELECT_COLOR[:3], rect, 3, border_radius=6)
        icon = pygame.transform.scale(imgs[piece_key(cls, color)], (40, 40))
        screen.blit(icon, (rect.x + 4, rect.y + 4))
        price = "free" if cls is King else str(PIECE_COST[cls])
        screen.blit(font.render(price, True, TEXT_COLOR), (rect.x + 48, rect.y + 14))
    pygame.draw.rect(screen, (60, 120, 60), DONE_RECT, border_radius=6)
    screen.blit(font.render("Done", True, TEXT_COLOR), (DONE_RECT.x + 28, DONE_RECT.y + 12))


def draw_home_rows(screen, shop, color):
    overlay = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
    overlay.fill(HOME_COLOR)
    for r in shop.home_rows(color):
        for c in range(shop.board.getCol()):
            if shop.board.empty((r, c)):
                screen.blit(overlay, sqr_to_pos((r, c)))


def draw_ghost(screen, imgs, ghost, color):
    if ghost is None:
        return
    cls, pos = ghost
    img = imgs[piece_key(cls, color)].copy()
    img.set_alpha(GHOST_ALPHA)
    off = (SQUARE - PIECE_SIZE) // 2
    x, y = sqr_to_pos(pos)
    screen.blit(img, (x + off, y + off))


def shop_turn(screen, clock, font, small, board_surf, imgs, shop, color):
    """One player's shopping. Returns True when they press Done, False if the window is closed."""
    board = shop.board
    selected_class, ghost, message = None, None, ""

    def confirm():
        nonlocal selected_class, ghost, message
        cls, pos = ghost
        ok, msg = shop.buy(color, cls, pos)
        message = "" if ok else msg
        ghost = None
        if cls is King:
            selected_class = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and ghost:
                    confirm()
                elif event.key == pygame.K_ESCAPE:
                    selected_class, ghost, message = None, None, ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if DONE_RECT.collidepoint(event.pos):
                    if shop.is_ready(color):
                        return True
                    message = "Place a king first"
                    continue
                hit = next((c for i, c in enumerate(SHOP_PIECES)
                            if palette_rect(i).collidepoint(event.pos)), None)
                if hit:
                    selected_class, ghost, message = hit, None, ""
                    continue
                square = pos_to_sqr(event.pos)
                if ghost and square == ghost[1]:
                    confirm()
                elif selected_class and board.in_bounds(square):
                    reason = shop.purchase_validation(color, selected_class, square)
                    if reason:
                        message = reason
                    else:
                        ghost, message = (selected_class, square), "Click again or press Enter to buy"

        screen.fill("black")
        screen.blit(board_surf, BOARD_ORGIN)
        if selected_class:
            draw_home_rows(screen, shop, color)
        draw_pieces(screen, board, imgs)
        draw_ghost(screen, imgs, ghost, color)
        header = font.render(f"{color.capitalize()}: {shop.budget[color]} points left", True, TEXT_COLOR)
        screen.blit(header, header.get_rect(center=(SCREEN_SIZE[0] // 2, 22)))
        note = small.render(message, True, TEXT_COLOR)
        screen.blit(note, note.get_rect(center=(SCREEN_SIZE[0] // 2, 46)))
        draw_palette(screen, small, imgs, color, shop, selected_class)
        pygame.display.flip()
        clock.tick(FPS)


def shop_screen(board, budget):
    """White shops, then black. Returns True if the game should start, False if the window was closed."""
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, pygame.RESIZABLE)
    pygame.display.set_caption("Shop")
    clock = pygame.time.Clock()
    font, small = pygame.font.SysFont(None, 36), pygame.font.SysFont(None, 26)
    board_surf, imgs = make_board(board), load_pieces()
    shop = Shop(board, budget)
    for color in ("white", "black"):
        if not shop_turn(screen, clock, font, small, board_surf, imgs, shop, color):
            pygame.quit()
            return False
    return True