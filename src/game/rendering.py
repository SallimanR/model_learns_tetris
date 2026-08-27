import pygame

from game.tetris import COLORS, HEIGHT, WIDTH


class Renderer:
    def __init__(self, cell: int):
        self.cell = cell
        board_px = (WIDTH * cell, HEIGHT * cell)
        panel_px = (5 * cell, HEIGHT * cell)
        self.screen = pygame.display.set_mode(
            (board_px[0] + panel_px[0], board_px[1])
        )
        self.font = pygame.font.Font(None, int(cell * 0.9))
        self.board_origin = (0, 0)
        self.panel_origin = (board_px[0] + cell, cell)

    def draw(self, tetris):
        self.screen.fill((20, 20, 20))
        self._draw_board(tetris)
        self._draw_ghost(tetris)
        self._draw_piece(tetris)
        self._draw_panel(tetris)
        pygame.display.flip()

    def _cell_rect(self, row, col, origin):
        ox, oy = origin
        return (
            ox + col * self.cell,
            oy + row * self.cell,
            self.cell - 1,
            self.cell - 1,
        )

    def _draw_board(self, tetris):
        for r in range(HEIGHT):
            for c in range(WIDTH):
                idx = tetris.board[r][c]
                if idx:
                    name = list(COLORS)[idx - 1]
                    rect = self._cell_rect(r, c, self.board_origin)
                    pygame.draw.rect(self.screen, COLORS[name], rect)

    def _draw_ghost(self, tetris):
        if tetris.game_over:
            return
        y = tetris._drop_y(tetris.shape, tetris.rotation, tetris.x)
        for (r, c) in tetris.cells(x=tetris.x, y=y):
            if r < 0:
                continue
            rect = self._cell_rect(r, c, self.board_origin)
            pygame.draw.rect(self.screen, COLORS[tetris.shape], rect, 1)

    def _draw_piece(self, tetris):
        if tetris.game_over:
            return
        for (r, c) in tetris.cells():
            if r < 0:
                continue
            rect = self._cell_rect(r, c, self.board_origin)
            pygame.draw.rect(self.screen, COLORS[tetris.shape], rect)

    def _draw_panel(self, tetris):
        ox, oy = self.panel_origin
        score = self.font.render(f"Score {tetris.score}", True, (255, 255, 255))
        lines = self.font.render(f"Lines {tetris.lines}", True, (255, 255, 255))
        self.screen.blit(score, (ox, oy))
        self.screen.blit(lines, (ox, oy + self.cell))
        if tetris.game_over:
            over = self.font.render("GAME OVER", True, (255, 0, 0))
            self.screen.blit(over, (ox, oy + self.cell * 4))
