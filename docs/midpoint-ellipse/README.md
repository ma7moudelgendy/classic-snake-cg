# Midpoint Ellipse Algorithm (خوارزمية نقطة المنتصف لرسم القطع الناقص)

## 1. الهدف والفكرة الأساسية
القطع الناقص (Ellipse) لا يمتلك تماثلاً ثمانياً مثل الدائرة لأن $r_x \ne r_y$، لكنه يمتلك **تماثلاً رباعياً (4-Way Symmetry)**. لذلك تحسب الخوارزمية الربع الأول فقط وتنقله إلى الأرباع الأربعة، مع تقسيم الربع الأول إلى منطقتين بناءً على ميل المماس:
- **Region 1**: الميل $> -1$ (نتحرك خطوة ثابتة في $x$).
- **Region 2**: الميل $\le -1$ (نتحرك خطوة ثابتة في $y$).

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
دالة القطع الناقص:
$$f_{\text{ellipse}}(x, y) = r_y^2 x^2 + r_x^2 y^2 - r_x^2 r_y^2$$
نقطة البداية: $(x, y) = (0, r_y)$، حيث:
$$dx = 2 r_y^2 x, \quad dy = 2 r_x^2 y$$

### Region 1 (طالما $dx < dy$):
- معامل القرار الابتدائي:
  $$p_1 = r_y^2 - r_x^2 r_y + \frac{1}{4} r_x^2$$
- في كل خطوة: $x \leftarrow x + 1, \quad dx \leftarrow dx + 2r_y^2$
  - إذا $p_1 < 0$: $p_1 \leftarrow p_1 + dx + r_y^2$
  - وإلا: $y \leftarrow y - 1, \quad dy \leftarrow dy - 2r_x^2, \quad p_1 \leftarrow p_1 + dx - dy + r_y^2$

### Region 2 (طالما $y \ge 0$):
- معامل القرار الابتدائي عند آخر نقطة $(x, y)$ من Region 1:
  $$p_2 = r_y^2 \left(x + \frac{1}{2}\right)^2 + r_x^2 (y - 1)^2 - r_x^2 r_y^2$$
- في كل خطوة: $y \leftarrow y - 1, \quad dy \leftarrow dy - 2r_x^2$
  - إذا $p_2 > 0$: $p_2 \leftarrow p_2 + r_x^2 - dy$
  - وإلا: $x \leftarrow x + 1, \quad dx \leftarrow dx + 2r_y^2, \quad p_2 \leftarrow p_2 + r_x^2 - dy + dx$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
Start (center, rx, ry)
  ├── x = 0, y = ry
  ├── Region 1 (while 2*ry^2*x < 2*rx^2*y):
  │     ├── plot_4_symmetric(x, y) [or horizontal span]
  │     └── step x (+1), optionally y (-1) using p1
  └── Region 2 (while y >= 0):
        ├── plot_4_symmetric(x, y) [or horizontal span]
        └── step y (-1), optionally x (+1) using p2
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/midpoint_ellipse.py`
  - `draw_ellipse_midpoint(canvas, center, rx, ry, color)`: رسم محيط القطع الناقص.
  - `draw_filled_ellipse_midpoint(canvas, center, rx, ry, color)`: ملء القطع الناقص بالصفوف الأفقية.
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py`):
  1. **`draw_bonus_food_midpoint_ellipse`**: رسم جسم الـ `BonusFood` البيضاوي مع إطار خارجي.
  2. **`draw_snake_eyes_midpoint_ellipse`**: رسم عيني الثعبان البيضاويتين، مع تغيير `(rx, ry)` ديناميكياً حسب اتجاه الحركة (`rx=2, ry=4` للرأسية، و`rx=4, ry=2` للأفقية).

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **لماذا نقسم الربع الأول لمنطقتين؟** لأن في Region 1 يتغير $y$ ببطء مقارنة بـ $x$، وعندما يصبح الميل أكثر حدة (Region 2) لو استمرينا في زيادة $x$ بمقدار 1 ستظهر فراغات رأسية في الرسم، لذا ننتقل للتحكم بـ $y$.
- التماثل الرباعي يرسم النقاط: $(x_c \pm x, y_c \pm y)$.
