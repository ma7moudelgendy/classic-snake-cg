# Classic Snake — Computer Graphics Engine

A retro Nokia-style **Classic Snake** game built in Python from first principles to practice fundamental **Computer Graphics (CG) rasterization and transformation algorithms**.

Instead of using built-in library drawing primitives (`pygame.draw.line`, `pygame.draw.circle`, `pygame.draw.ellipse`, `pygame.draw.polygon`, etc.), **every single visual element** is drawn **pixel by pixel** onto an abstract `Canvas` (`FrameBuffer` or `PygameCanvas`).

> 📚 **Arabic Study Docs**: Complete Arabic explanations, mathematical formulas, flow diagrams, and code mappings for every algorithm are available in [`docs/README.md`](docs/README.md).

---

## 🎮 How the Game Works

- **Arena**: A `24 × 18` grid (`24 px` cells + `48 px` top HUD bar = `576 × 480` window).
- **The Snake**: Starts with **4 segments** moving `RIGHT`. Steer with Arrow keys or `W/A/S/D` (direct 180° reversals are blocked).
- **Regular Food**: Spawns on a random unoccupied cell. Eating it awards **+10 points** and grows the snake by **1 segment**.
- **Bonus Food**: Every **5 regular foods eaten**, a timed bonus food spawns for **50 game ticks**, awarding **20 to 50 points** based on remaining time (`max(20, int(50 * life_ratio))`).
- **Dynamic Speed**: Starts at `140 ms` per step and speeds up as your score increases (down to `70 ms`).
- **Game Over**: Triggered by hitting the arena walls or the snake's own body.
- **Themes**: Press `T` to toggle between **Nokia 3310 LCD** and **Dark Retro**.

---

## 🎨 Computer Graphics Algorithms Implemented (9 Algorithms)

All algorithms live in `cg_snake/graphics/` and operate purely on `Canvas.set_pixel(x, y, color)`:

| # | Algorithm | Where Used in the Game | Module | Arabic Docs |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **DDA Line Algorithm** | Background grid lines & HUD separator | `cg_snake/graphics/dda.py` | [`docs/dda-line`](docs/dda-line/README.md) |
| 2 | **Bresenham's Line Algorithm** | Arena border, straight snake segments & connectors | `cg_snake/graphics/bresenham.py` | [`docs/bresenham-line`](docs/bresenham-line/README.md) |
| 3 | **Parametric Line Algorithm** | Snake forked tongue & bonus food countdown bar | `cg_snake/graphics/parametric_line.py` | [`docs/parametric-line`](docs/parametric-line/README.md) |
| 4 | **Midpoint Circle Algorithm** | Regular food, snake head & Hermite brush | `cg_snake/graphics/midpoint_circle.py` | [`docs/midpoint-circle`](docs/midpoint-circle/README.md) |
| 5 | **Midpoint Ellipse Algorithm** | Bonus food & directional snake eyes | `cg_snake/graphics/midpoint_ellipse.py` | [`docs/midpoint-ellipse`](docs/midpoint-ellipse/README.md) |
| 6 | **Cubic Hermite Curve** | Smooth $C^1$ 90° turns in the snake body | `cg_snake/graphics/hermite.py` | [`docs/cubic-hermite-curve`](docs/cubic-hermite-curve/README.md) |
| 7 | **Convex Polygon Scan-Line Fill** | Tapered snake tail tip & sheared food leaf | `cg_snake/graphics/polygon_fill.py` | [`docs/convex-polygon-scan-line-fill`](docs/convex-polygon-scan-line-fill/README.md) |
| 8 | **General Scan-Line Polygon Fill (ET/AET)** | Concave 5-pointed star emblems (HUD & bonus food) | `cg_snake/graphics/polygon_fill.py` | [`docs/general-scan-line-polygon-fill`](docs/general-scan-line-polygon-fill/README.md) |
| 9 | **2D Homogeneous Transformations** | Translation, Scaling, Rotation, Reflection, Shearing | `cg_snake/graphics/transformations.py` | [`docs/2d-homogeneous-transformations`](docs/2d-homogeneous-transformations/README.md) |

---

## 🏛️ Architecture & SOLID Principles

- **Single Responsibility Principle (SRP)**: `graphics/` has pure math/rasterizers, `model/` has pure game rules, `core/canvas.py` abstracts pixel buffers, `rendering/` maps entities to algorithms, and `app.py` runs the loop.
- **Open/Closed Principle (OCP)**: New algorithms or `Theme` palettes can be added without modifying existing logic.
- **Liskov Substitution Principle (LSP)**: `FrameBuffer` (headless tests) and `PygameCanvas` (live window) both implement `Canvas`.
- **Interface Segregation & Dependency Inversion (ISP / DIP)**: `GameRenderer` depends on the abstract `Canvas` interface; `GameState` depends only on grid `Point`s.

---

## 🕹️ Controls

| Key | Action |
| :--- | :--- |
| **Arrow Keys / W, A, S, D** | Steer the snake |
| **Space** | Start / Resume / Restart |
| **P** | Pause / Resume |
| **T** | Toggle theme (Nokia 3310 LCD ↔ Dark Retro) |
| **Esc** | Exit game |

---

## 🚀 Setup & Running

```bash
pip install pygame-ce

# Run unit tests
python -m unittest discover tests -v

# Launch the game
python main.py
```
