import pygame

from game.rendering import Renderer
from game.tetris import Tetris

GRAVITY_MS = 800


class Game:
    def __init__(self, cell: int = 30):
        pygame.init()
        pygame.display.set_caption("Tetris")
        self.renderer = Renderer(cell)
        self.tetris = Tetris()
        self.clock = pygame.time.Clock()
        self.running = True
        self.last_fall = pygame.time.get_ticks()

    def start(self):
        while self.running:
            self._handle_events()
            self._apply_gravity()
            self.renderer.draw(self.tetris)
            self.clock.tick(60)
        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and not self.tetris.game_over:
                if event.key == pygame.K_LEFT:
                    self.tetris.move(-1)
                elif event.key == pygame.K_RIGHT:
                    self.tetris.move(1)
                elif event.key == pygame.K_UP:
                    self.tetris.rotate()
                elif event.key == pygame.K_DOWN:
                    self.tetris.soft_drop()
                elif event.key == pygame.K_SPACE:
                    self.tetris.hard_drop()
                    self.last_fall = pygame.time.get_ticks()
                elif event.key == pygame.K_r:
                    self.tetris.reset()

    def _apply_gravity(self):
        if self.tetris.game_over:
            return
        now = pygame.time.get_ticks()
        if now - self.last_fall >= GRAVITY_MS:
            self.tetris.soft_drop()
            self.last_fall = now
