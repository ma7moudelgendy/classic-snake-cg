# Bresenham's Line Algorithm (خوارزمية بريسنهام لرسم الخطوط)

## 1. الهدف والفكرة الأساسية
خوارزمية **Bresenham** ترسم الخط المستقيم بين نقطتين $P_1(x_1, y_1)$ و $P_2(x_2, y_2)$ باستخدام **الأعداد الصحيحة فقط (Integer Arithmetic)** بدون أي عمليات قسمة أو أعداد عشرية أثناء الحلقة، مما يجعلها سريعة جداً ودقيقة.

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
النسخة المعممة لجميع الأثمان (All 8 Octants) المستخدمة في الكود:
1. احسب المسافات المطلقة واتجاه الحركة:
   $$dx = |x_2 - x_1|, \quad dy = -|y_2 - y_1|$$
   $$sx = \begin{cases} 1 & x_1 < x_2 \\ -1 & \text{otherwise} \end{cases}, \quad sy = \begin{cases} 1 & y_1 < y_2 \\ -1 & \text{otherwise} \end{cases}$$
2. معامل الخطأ الابتدائي:
   $$\text{err} = dx + dy$$
3. داخل الحلقة حتى الوصول إلى $(x_2, y_2)$:
   - ارسم البكسل $(x_1, y_1)$
   - احسب $e_2 = 2 \cdot \text{err}$
   - إذا كان $e_2 \ge dy$: إذن $\text{err} \leftarrow \text{err} + dy$ و $x_1 \leftarrow x_1 + sx$
   - إذا كان $e_2 \le dx$: إذن $\text{err} \leftarrow \text{err} + dx$ و $y_1 \leftarrow y_1 + sy$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
Start (p1, p2)
  ├── dx = |x2 - x1|, dy = -|y2 - y1|
  ├── sx = +1/-1, sy = +1/-1
  ├── err = dx + dy
  └── Loop:
        ├── set_pixel(x1, y1)
        ├── if (x1 == x2 and y1 == y2) break
        ├── e2 = 2 * err
        ├── if e2 >= dy: err += dy; x1 += sx
        └── if e2 <= dx: err += dx; y1 += sy
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/bresenham.py`
  - `draw_line_bresenham(canvas, p1, p2, color)`: رسم خط مستقيم في أي اتجاه.
  - `draw_rect_bresenham(canvas, top_left, bottom_right, color)`: رسم إطار مستطيل من 4 خطوط بريسنهام.
  - `draw_filled_rect_bresenham(canvas, top_left, bottom_right, color)`: ملء مستطيل عن طريق رسم صفوف أفقية متتالية بخطوط بريسنهام.
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py` و `hermite.py`):
  1. **`draw_arena_border_bresenham`**: رسم الإطار الخارجي لساحة اللعب (الجدران).
  2. **`draw_snake`**: رسم خلايا جسم الثعبان المستقيمة والوصلات بينها لمنع أي فراغات.
  3. **`draw_cubic_hermite`**: ربط نقاط المنحنى المتتالية بخطوط بريسنهام.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **لماذا هي أسرع من DDA؟** لأنها تعتمد على الجمع والطرح والضرب في 2 (إزاحة بتات) على أعداد صحيحة فقط.
- **متى يختار القرار التحرك قطرياً؟** عندما يتحقق الشرطان معاً ($e_2 \ge dy$ و $e_2 \le dx$) في نفس الدورة.
