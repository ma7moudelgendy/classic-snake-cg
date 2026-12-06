# Classic Snake — Computer Graphics Engine

A retro Nokia-style **Classic Snake** game built in Python from first principles to practice fundamental **Computer Graphics (CG) rasterization algorithms**.

Instead of using built-in library drawing primitives (`pygame.draw.line`, `pygame.draw.circle`, `pygame.draw.ellipse`, etc.), **every single visual element**—the grid, borders, snake body, smooth turns, head, eyes, food, bonus food, and HUD text—is drawn **pixel by pixel** onto an abstract `Canvas` (`FrameBuffer` or `PygameCanvas`).

---

## 🎮 How the Game Works

### Gameplay & Rules
- **Arena**: A `24 × 18` grid (with `24 px` cells by default in `main.py`, plus a `48 px` top HUD bar, giving a `576 × 480` window).
- **The Snake**: Starts in the middle-left of the arena with **4 segments** moving `RIGHT`. You steer it with the Arrow keys or `W/A/S/D`. Direct 180° reversals are blocked to prevent accidental self-collision.
- **Regular Food**: Spawns on a random unoccupied cell. Eating it awards **+10 points** and grows the snake by **1 segment**.
- **Bonus Food**: Every **5 regular foods eaten**, a timed bonus food spawns for **50 game ticks**. A countdown bar appears in the HUD; eating it before it expires awards **20 to 50 points** proportional to the remaining time (`max(20, int(50 * life_ratio))`).
- **Dynamic Speed**: The game starts at `140 ms` per step (~7 moves/sec) and gradually speeds up as your score increases (every 50 points reduces the interval by `8 ms`, down to a minimum of `70 ms`).
- **Game Over**: Occurs immediately if the snake's head hits the arena wall or any part of its own body. Your highest score in the session is tracked as `HI`.
- **Themes**: Press `T` at any time to switch between **Nokia 3310 LCD** (classic 4-shade green) and **Dark Retro** (neon dark mode).

---

## 🎨 How Each Graphics Algorithm Is Used in the Game

All rasterization algorithms live in `cg_snake/graphics/` and operate purely on `Canvas.set_pixel(x, y, color)`. `GameRenderer` (`cg_snake/rendering/game_renderer.py`) maps each game entity to its corresponding algorithm:

### 1. DDA (Digital Differential Analyzer) — `cg_snake/graphics/dda.py`
- **What it draws in the game**:
  - **Background Grid Lines** (`draw_grid_dda`): Draws all vertical and horizontal cell divider lines across the `24 × 18` arena.
  - **Score Bar Separator** (`draw_hud`): Draws the horizontal divider line separating the top HUD (`SCORE` / `HI`) from the playfield.
  - **Bonus Food Timer Bar** (`draw_hud`): Draws the shrinking horizontal progress bar in the HUD while a bonus food is active.
- **How it works**: Calculates $\Delta x = x_2 - x_1$, $\Delta y = y_2 - y_1$, and `steps = max(|dx|, |dy|)`. It steps from `p1` to `p2` by floating-point increments `dx / steps` and `dy / steps`, rounding `(x, y)` at each step to plot pixels.

### 2. Bresenham's Line Algorithm — `cg_snake/graphics/bresenham.py`
- **What it draws in the game**:
  - **Arena Outer Border** (`draw_arena_border_bresenham` → `draw_rect_bresenham`): Draws the 4 outer walls around the playfield.
  - **Straight Snake Body Segments** (`draw_snake` → `draw_filled_rect_bresenham`): Draws each non-corner body cell as a filled square using horizontal Bresenham spans.
  - **Segment Connectors** (`draw_snake` → `draw_line_bresenham`): Connects consecutive non-corner body segments with thick Bresenham lines so there are no gaps between cells.
  - **Bézier Curve Segments**: Used internally by `draw_quadratic_bezier` to connect consecutive sampled curve points.
- **How it works**: Uses pure integer arithmetic (`dx`, `dy`, and error term `err = dx + dy`) to step pixel-by-pixel across all 8 octants without floating-point division.

### 3. Midpoint Circle Algorithm — `cg_snake/graphics/midpoint_circle.py`
- **What it draws in the game**:
  - **Regular Food** (`draw_food_midpoint_circle`): Draws a filled circle (`draw_filled_circle_midpoint`) for the food body and a 1-pixel outline (`draw_circle_midpoint`) for its highlight rim.
  - **Snake Head** (`draw_snake_head_midpoint_circle`): Draws the snake's rounded head using `draw_filled_circle_midpoint`.
  - **Bézier Turn Brush**: Used internally by `draw_quadratic_bezier` to give rounded thickness to the snake's turns.
- **How it works**: Computes one octant starting at `(0, r)` with initial decision parameter `p = 1 - r`, updating `p += 2x + 1` or `p += 2(x - y) + 1`, and mirrors across all 8 octants (or fills horizontal spans between symmetric `x` bounds for filled circles).

### 4. Midpoint Ellipse Algorithm — `cg_snake/graphics/midpoint_ellipse.py`
- **What it draws in the game**:
  - **Bonus Food** (`draw_bonus_food_midpoint_ellipse`): Draws an oval fruit/insect shape using `draw_filled_ellipse_midpoint` with a contrasting outline (`draw_ellipse_midpoint`).
  - **Snake Eyes** (`draw_snake_eyes_midpoint_ellipse`): Draws two oval eyes on the snake's head using `draw_filled_ellipse_midpoint`, oriented dynamically based on the snake's current `Direction` (`UP`/`DOWN` use vertical ellipses `rx=2, ry=4`; `LEFT`/`RIGHT` use horizontal ellipses `rx=4, ry=2`), plus a 1-pixel pupil at each eye's center.
- **How it works**: Splits the first quadrant into **Region 1** (`slope > -1`, stepping in `x`) and **Region 2** (`slope <= -1`, stepping in `y`), mirroring across 4 quadrants.

### 5. Quadratic Bézier Curves — `cg_snake/graphics/bezier.py`
- **What it draws in the game**:
  - **Smooth Snake Body Turns** (`draw_turn_bezier`): Whenever `Snake.get_corner_indices()` detects a 90° bend at segment `i`, the renderer replaces the sharp square corner with a smooth quadratic Bézier curve.
- **How it works**:
  - Control points: $P_0$ is the midpoint between the previous segment and the corner, $P_1$ is the corner cell center, and $P_2$ is the midpoint between the corner and the next segment.
  - Evaluates $B(t) = (1-t)^2 P_0 + 2(1-t)t P_1 + t^2 P_2$ for $t \in [0, 1]$, connecting points with Bresenham lines and Midpoint Circle thickness brushes matching the snake body width (`cell_size - 4`).

### 6. 5×7 Bitmap Font Engine — `cg_snake/rendering/font.py`
- **What it draws in the game**:
  - **HUD Text & Overlays** (`draw_hud`, `draw_overlays`): Renders `SCORE:0000`, `HI:0000`, `PRESS SPACE TO START`, `PAUSED`, `GAME OVER`, and `PRESS SPACE TO RETRY` pixel by pixel from 5×7 binary bitmasks.

---

## 🏛️ Architecture & SOLID Principles

- **Single Responsibility Principle (SRP)**:
  - `graphics/`: Pure algorithmic rasterizers with zero game logic.
  - `model/`: Pure game rules and state simulation with zero UI/graphics dependencies (100% unit-testable headlessly).
  - `core/canvas.py`: Pixel buffer abstraction (`Canvas`, `FrameBuffer`, `PygameCanvas`).
  - `rendering/`: Translates domain models into pixel-plotting operations.
  - `app.py`: Manages the window, input events, timestep loop, and rendering trigger.
- **Open/Closed Principle (OCP)**:
  - New rasterization algorithms or `Theme` palettes can be added without modifying existing algorithms or game logic.
- **Liskov Substitution Principle (LSP)**:
  - `FrameBuffer` (headless in-memory buffer for tests) and `PygameCanvas` (Pygame `PixelArray` adapter) are interchangeable through the `Canvas` interface.
- **Interface Segregation & Dependency Inversion (ISP / DIP)**:
  - `GameRenderer` depends only on the abstract `Canvas` interface, while `GameState` depends only on grid coordinates (`Point`).

---

## 📁 File Structure

```text
cg_project/
├── main.py                          # Entry point (24x18 grid, 24px cells, 60 FPS)
├── cg_snake/
│   ├── __init__.py
│   ├── app.py                       # Main game loop, clock pacing, input dispatcher
│   ├── core/
│   │   ├── __init__.py
│   │   ├── geometry.py              # Point, PointF, Color primitives
│   │   └── canvas.py                # Abstract Canvas, FrameBuffer, PygameCanvas
│   ├── graphics/
│   │   ├── __init__.py
│   │   ├── dda.py                   # DDA line rasterizer
│   │   ├── bresenham.py             # Bresenham line & rectangle rasterizers
│   │   ├── midpoint_circle.py       # Midpoint circle (outline & filled)
│   │   ├── midpoint_ellipse.py      # Midpoint ellipse (outline & filled)
│   │   └── bezier.py                # Quadratic Bézier curve rasterizer
│   ├── model/
│   │   ├── __init__.py
│   │   ├── direction.py             # UP, DOWN, LEFT, RIGHT vectors
│   │   ├── snake.py                 # Snake movement, growth & 90° corner detection
│   │   ├── food.py                  # Food and timed BonusFood entities
│   │   └── game_state.py            # Collisions, scoring, spawning, game states
│   └── rendering/
│       ├── __init__.py
│       ├── theme.py                 # NOKIA_THEME and NEON_THEME palettes
│       ├── font.py                  # 5x7 bitmap font pixel rasterizer
│       └── game_renderer.py         # Maps game entities to CG algorithms
└── tests/
    ├── test_algorithms.py           # Unit tests for all 5 CG algorithms
    ├── test_game_logic.py           # Unit tests for movement, growth, collisions
    └── test_renderer.py             # Headless rendering tests on FrameBuffer
```

---

## 🕹️ Controls

| Key | Action |
| :--- | :--- |
| **Arrow Keys / W, A, S, D** | Steer the snake |
| **Space** | Start game / Resume from pause / Restart after Game Over |
| **P** | Pause / Resume |
| **T** | Toggle theme (Nokia 3310 LCD ↔ Dark Retro) |
| **Esc** | Exit game |

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.10+
- `pygame-ce` (or `pygame`)

```bash
pip install pygame-ce
```

### Run Unit Tests
```bash
python -m unittest discover tests
```

### Launch the Game
```bash
python main.py
```
