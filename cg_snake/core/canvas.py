"""Canvas abstractions and pixel buffer."""
from abc import ABC, abstractmethod
from typing import Optional
from cg_snake.core.geometry import Color


class Canvas(ABC):
    """Abstract Canvas interface for pixel-level drawing."""

    @property
    @abstractmethod
    def width(self) -> int:
        pass

    @property
    @abstractmethod
    def height(self) -> int:
        pass

    @abstractmethod
    def set_pixel(self, x: int, y: int, color: Color) -> None:
        """Plot a single pixel at (x, y) with bounds checking."""
        pass

    @abstractmethod
    def get_pixel(self, x: int, y: int) -> Optional[Color]:
        """Get pixel color at (x, y) if within bounds."""
        pass

    @abstractmethod
    def clear(self, color: Color) -> None:
        """Clear canvas with the given background color."""
        pass

    def begin_frame(self) -> None:
        """Optional hook before a batch of pixel operations."""
        pass

    def end_frame(self) -> None:
        """Optional hook after a batch of pixel operations."""
        pass

    def __enter__(self) -> "Canvas":
        self.begin_frame()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.end_frame()


class FrameBuffer(Canvas):
    """
    Pure in-memory software pixel frame buffer.
    Independent of any UI library; perfect for headless tests and verification.
    """

    def __init__(self, width: int, height: int, default_color: Color = Color(0, 0, 0)):
        self._width = width
        self._height = height
        self._default_color = default_color
        self._pixels: list[list[Color]] = [
            [default_color for _ in range(width)] for _ in range(height)
        ]

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        if 0 <= x < self._width and 0 <= y < self._height:
            self._pixels[y][x] = color

    def get_pixel(self, x: int, y: int) -> Optional[Color]:
        if 0 <= x < self._width and 0 <= y < self._height:
            return self._pixels[y][x]
        return None

    def clear(self, color: Color) -> None:
        self._default_color = color
        for y in range(self._height):
            for x in range(self._width):
                self._pixels[y][x] = color

    @property
    def pixels(self) -> list[list[Color]]:
        return self._pixels


class PygameCanvas(Canvas):
    """
    Canvas adapter for a Pygame surface.
    Plots pixels directly into video memory via Pygame's PixelArray during frames,
    ensuring maximum performance without using any library geometric drawing functions.
    """

    def __init__(self, surface):
        self._surface = surface
        self._width = surface.get_width()
        self._height = surface.get_height()
        self._pixel_array = None

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    def begin_frame(self) -> None:
        if self._pixel_array is None:
            import pygame
            self._pixel_array = pygame.PixelArray(self._surface)

    def end_frame(self) -> None:
        if self._pixel_array is not None:
            self._pixel_array.close()
            self._pixel_array = None

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        if 0 <= x < self._width and 0 <= y < self._height:
            rgb = (color.r, color.g, color.b)
            if self._pixel_array is not None:
                self._pixel_array[x, y] = rgb
            else:
                self._surface.set_at((x, y), rgb)

    def get_pixel(self, x: int, y: int) -> Optional[Color]:
        if 0 <= x < self._width and 0 <= y < self._height:
            if self._pixel_array is not None:
                rgb = self._surface.unmap_rgb(self._pixel_array[x, y])
                return Color(rgb.r, rgb.g, rgb.b)
            rgb = self._surface.get_at((x, y))
            return Color(rgb.r, rgb.g, rgb.b)
        return None

    def clear(self, color: Color) -> None:
        # Clear pixel by pixel if PixelArray active, or surface.fill for background clear
        rgb = (color.r, color.g, color.b)
        if self._pixel_array is not None:
            self._pixel_array[:] = rgb
        else:
            self._surface.fill(rgb)
