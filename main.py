#!/usr/bin/env python3
"""Entry point for the Classic Snake Computer Graphics game."""
import sys
from cg_snake.app import SnakeApp


def main():
    app = SnakeApp(
        grid_width=24,
        grid_height=18,
        cell_size=24,
        hud_height=48,
        fps=60
    )
    app.run()


if __name__ == "__main__":
    main()
