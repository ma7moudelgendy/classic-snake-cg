"""Application coordinator and game loop."""
import sys
import pygame
from cg_snake.core.canvas import PygameCanvas
from cg_snake.model.direction import Direction
from cg_snake.model.game_state import GameState, GameStatus
from cg_snake.rendering.game_renderer import GameRenderer
from cg_snake.rendering.theme import NOKIA_THEME, NEON_THEME


class SnakeApp:
    """
    Main application orchestrator.
    Manages display window, input dispatch, fixed-timestep physics updates,
    and rendering.
    """

    def __init__(
        self,
        grid_width: int = 24,
        grid_height: int = 18,
        cell_size: int = 22,
        hud_height: int = 44,
        fps: int = 60,
    ):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size
        self.hud_height = hud_height
        self.fps = fps

        self.window_width = grid_width * cell_size
        self.window_height = hud_height + grid_height * cell_size

        self.state = GameState(grid_width=grid_width, grid_height=grid_height)
        self.current_theme_idx = 0
        self.themes = [NOKIA_THEME, NEON_THEME]
        self.renderer = GameRenderer(
            cell_size=cell_size,
            hud_height=hud_height,
            theme=self.themes[self.current_theme_idx]
        )

        self.running = False
        self.screen = None
        self.canvas = None
        self.clock = None

        # Game update pacing
        self.base_step_interval_ms = 140  # Nokia-like speed (~7 moves per sec)
        self.last_step_time = 0

    def _init_pygame(self) -> None:
        pygame.init()
        pygame.display.set_caption("Classic Snake (Computer Graphics Engine)")
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        self.canvas = PygameCanvas(self.screen)
        self.clock = pygame.time.Clock()

    def toggle_theme(self) -> None:
        """Cycles between themes (Nokia LCD vs Dark Retro)."""
        self.current_theme_idx = (self.current_theme_idx + 1) % len(self.themes)
        self.renderer.theme = self.themes[self.current_theme_idx]

    def handle_input(self, event: pygame.event.Event) -> None:
        """Translates Pygame events to game commands."""
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_t:
                self.toggle_theme()
            elif event.key == pygame.K_p:
                self.state.toggle_pause()
            elif event.key == pygame.K_SPACE:
                if self.state.status == GameStatus.START:
                    self.state.status = GameStatus.RUNNING
                elif self.state.status == GameStatus.GAME_OVER:
                    self.state.reset()
                elif self.state.status == GameStatus.PAUSED:
                    self.state.toggle_pause()
            # Directional inputs
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.state.snake.set_direction(Direction.UP)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.state.snake.set_direction(Direction.DOWN)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.state.snake.set_direction(Direction.LEFT)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.state.snake.set_direction(Direction.RIGHT)

    def current_step_interval(self) -> int:
        """Calculates step interval in ms, gently speeding up as score increases."""
        speed_factor = min(self.state.score // 50, 8)
        return max(70, self.base_step_interval_ms - speed_factor * 8)

    def run(self) -> None:
        """Runs the main game and rendering loop."""
        self._init_pygame()
        self.running = True
        self.last_step_time = pygame.time.get_ticks()

        while self.running:
            current_time = pygame.time.get_ticks()

            # Handle events
            for event in pygame.event.get():
                self.handle_input(event)

            # Update game physics at controlled pace
            interval = self.current_step_interval()
            if self.state.status == GameStatus.RUNNING:
                if current_time - self.last_step_time >= interval:
                    self.state.update()
                    self.last_step_time = current_time

            # Render frame pixel-by-pixel
            with self.canvas:
                self.renderer.render(self.canvas, self.state)

            pygame.display.flip()
            self.clock.tick(self.fps)

        pygame.quit()
