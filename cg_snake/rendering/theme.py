"""Color themes for the retro snake graphics display."""
from dataclasses import dataclass
from cg_snake.core.geometry import Color


@dataclass(frozen=True)
class Theme:
    """Palette definitions for rendering."""
    name: str
    bg: Color
    grid: Color
    border: Color
    hud_separator: Color
    hud_text: Color
    snake_body: Color
    snake_head: Color
    snake_eye: Color
    snake_pupil: Color
    food: Color
    food_highlight: Color
    bonus_food: Color
    bonus_rim: Color
    turn_curve: Color


# Classic Nokia 3310 / GameBoy 4-color LCD palette
NOKIA_THEME = Theme(
    name="Nokia 3310 LCD",
    bg=Color(155, 188, 15),          # #9bbc0f (lightest green)
    grid=Color(139, 172, 15),        # #8bac0f (subtle grid dots/lines)
    border=Color(15, 56, 15),        # #0f380f (darkest green)
    hud_separator=Color(15, 56, 15), # #0f380f
    hud_text=Color(15, 56, 15),
    snake_body=Color(15, 56, 15),
    snake_head=Color(15, 56, 15),
    snake_eye=Color(155, 188, 15),
    snake_pupil=Color(15, 56, 15),
    food=Color(48, 98, 48),          # #306230
    food_highlight=Color(15, 56, 15),
    bonus_food=Color(48, 98, 48),
    bonus_rim=Color(15, 56, 15),
    turn_curve=Color(15, 56, 15),
)

# Dark Arcade Neon / Cyberpunk theme
NEON_THEME = Theme(
    name="Dark Retro",
    bg=Color(18, 22, 28),
    grid=Color(28, 36, 48),
    border=Color(0, 230, 118),
    hud_separator=Color(0, 230, 118),
    hud_text=Color(240, 240, 240),
    snake_body=Color(0, 200, 83),
    snake_head=Color(105, 240, 174),
    snake_eye=Color(255, 255, 255),
    snake_pupil=Color(0, 0, 0),
    food=Color(255, 61, 0),
    food_highlight=Color(255, 171, 145),
    bonus_food=Color(255, 214, 0),
    bonus_rim=Color(255, 255, 255),
    turn_curve=Color(0, 200, 83),
)
