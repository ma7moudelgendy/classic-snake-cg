# التوثيق الشامل لمشروع Classic Snake — محرك رسوميات حاسوبية (Computer Graphics)

## 1. الهدف من المشروع (Project Goal)

الهدف الأساسي من هذا المشروع هو **التطبيق العملي لمادة الرسوميات الحاسوبية (Computer Graphics)** من الصفر، عن طريق بناء لعبة **Snake الكلاسيكية** بدون استخدام أي دوال رسم جاهزة من المكتبات (مثل `pygame.draw.line` أو `pygame.draw.circle` أو `pygame.draw.ellipse` أو `pygame.draw.polygon`).

كل بكسل يظهر على الشاشة يتم حسابه ورسمه **بكسل ببكسل (`set_pixel`)** باستخدام الخوارزميات الرياضية الأساسية في الرسوميات الحاسوبية، مع فصل تام بين منطق اللعبة (`model/`) وخوارزميات الرسم (`graphics/`) وطبقة العرض (`rendering/`) وفق مبادئ **SOLID**.

---

## 2. المعمارية وتدفق البيانات في الكود (Codebase Architecture & Flow)

```text
main.py
  └── SnakeApp (cg_snake/app.py)
        ├── GameState (cg_snake/model/game_state.py)   <-- منطق اللعبة فقط (بدون أي رسم)
        │     ├── Snake (model/snake.py)
        │     ├── Food / BonusFood (model/food.py)
        │     └── Direction (model/direction.py)
        ├── PygameCanvas / FrameBuffer (cg_snake/core/canvas.py) <-- واجهة البكسل (set_pixel)
        └── GameRenderer (cg_snake/rendering/game_renderer.py)   <-- يربط حالة اللعبة بالخوارزميات
              ├── cg_snake/graphics/*.py   <-- خوارزميات الرسوميات الحاسوبية التسع
              ├── cg_snake/rendering/font.py
              └── cg_snake/rendering/theme.py
```

### دورة الإطار الواحد (Frame Flow)
1. **`SnakeApp.run()`**: يلتقط ضغطات المفاتيح (الأسهم / `WASD` / `Space` / `P` / `T` / `Esc`) ويمررها إلى `GameState`.
2. **`GameState.update()`**: يحرك الثعبان خطوة واحدة على الشبكة (`24×18`)، يفحص التصادم مع الجدران أو الجسم، ويحدث النقاط والأكل العادي والـ `BonusFood`.
3. **`GameRenderer.render(canvas, state)`**:
   - يمسح الشاشة بلون الخلفية عبر `canvas.clear(...)`.
   - يرسم خطوط الشبكة والخط الفاصل للـ HUD عبر **DDA**.
   - يرسم حدود الساحة وجسم الثعبان المستقيم عبر **Bresenham**.
   - يرسم الانعطافات الناعمة (الزوايا 90°) عبر **Cubic Hermite Curve**.
   - يرسم ذيل الثعبان وورقة التفاحة عبر **Convex Polygon Scan-Line Fill** مع **2D Homogeneous Transformations**.
   - يرسم النجمة الخماسية المقعرة في الـ HUD وداخل الـ Bonus Food عبر **General Scan-Line Polygon Fill (ET/AET)** مع **2D Rotation & Scaling**.
   - يرسم الأكل العادي ورأس الثعبان عبر **Midpoint Circle**.
   - يرسم الـ Bonus Food وعيني الثعبان عبر **Midpoint Ellipse**.
   - يرسم اللسان المتشعب وشريط مؤقت الـ Bonus Food عبر **Parametric Line** مع **2D Reflection, Rotation, Translation**.
4. **`pygame.display.flip()`**: يعرض محتوى `PygameCanvas` على الشاشة.

---

## 3. فهرس الخوارزميات والدروس (Algorithms Index)

| # | الخوارزمية | الدور في اللعبة | ملف الكود | ملف الشرح (عربي) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **DDA Line Algorithm** | خطوط الشبكة والخط الفاصل للـ HUD | `cg_snake/graphics/dda.py` | [dda-line](dda-line/README.md) |
| 2 | **Bresenham's Line Algorithm** | إطار الساحة وأجزاء جسم الثعبان المستقيمة | `cg_snake/graphics/bresenham.py` | [bresenham-line](bresenham-line/README.md) |
| 3 | **Parametric Line Algorithm** | لسان الثعبان المتشعب وشريط عداد الـ Bonus | `cg_snake/graphics/parametric_line.py` | [parametric-line](parametric-line/README.md) |
| 4 | **Midpoint Circle Algorithm** | الأكل العادي ورأس الثعبان | `cg_snake/graphics/midpoint_circle.py` | [midpoint-circle](midpoint-circle/README.md) |
| 5 | **Midpoint Ellipse Algorithm** | الـ Bonus Food وعينا الثعبان | `cg_snake/graphics/midpoint_ellipse.py` | [midpoint-ellipse](midpoint-ellipse/README.md) |
| 6 | **Cubic Hermite Curve** | تنعيم انعطافات الثعبان (90°) | `cg_snake/graphics/hermite.py` | [cubic-hermite-curve](cubic-hermite-curve/README.md) |
| 7 | **Convex Polygon Scan-Line Fill** | ذيل الثعبان المدبب وورقة الأكل العادي | `cg_snake/graphics/polygon_fill.py` | [convex-polygon-scan-line-fill](convex-polygon-scan-line-fill/README.md) |
| 8 | **General Scan-Line Polygon Fill** | النجمة الخماسية المقعرة (HUD & Bonus) | `cg_snake/graphics/polygon_fill.py` | [general-scan-line-polygon-fill](general-scan-line-polygon-fill/README.md) |
| 9 | **2D Homogeneous Transformations** | النقل، التحجيم، الدوران، الانعكاس، القص | `cg_snake/graphics/transformations.py` | [2d-homogeneous-transformations](2d-homogeneous-transformations/README.md) |
