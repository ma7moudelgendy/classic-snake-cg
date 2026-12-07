# DDA Line Algorithm (خوارزمية محلل الفروق الرقمي)

## 1. الهدف والفكرة الأساسية
خوارزمية **DDA (Digital Differential Analyzer)** هي خوارزمية خطية بسيطة تعتمد على **الأعداد العشرية (Floating-Point)** لحساب نقاط الخط المستقيم بين نقطتين $P_1(x_1, y_1)$ و $P_2(x_2, y_2)$ عن طريق أخذ خطوات متساوية على طول المحور الأكبر ($\Delta x$ أو $\Delta y$).

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
1. احسب الفروق:
   $$\Delta x = x_2 - x_1, \quad \Delta y = y_2 - y_1$$
2. حدد عدد الخطوات بناءً على المحور ذي المسافة الأكبر (حتى لا تظهر فراغات):
   $$\text{steps} = \max(|\Delta x|, |\Delta y|)$$
3. احسب مقدار الزيادة في كل خطوة:
   $$x_{\text{inc}} = \frac{\Delta x}{\text{steps}}, \quad y_{\text{inc}} = \frac{\Delta y}{\text{steps}}$$
4. ابدأ من $(x, y) = (x_1, y_1)$، وفي كل تكرار من `0` إلى `steps`:
   - ارسم البكسل عند $(\text{round}(x), \text{round}(y))$
   - حدّث: $x \leftarrow x + x_{\text{inc}}, \quad y \leftarrow y + y_{\text{inc}}$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
Start (p1, p2)
  ├── dx = p2.x - p1.x, dy = p2.y - p1.y
  ├── steps = max(|dx|, |dy|)
  ├── if steps == 0 -> set_pixel(p1) & return
  ├── x_inc = dx / steps, y_inc = dy / steps
  └── Loop i = 0 .. steps:
        ├── set_pixel(round(x), round(y))
        └── x += x_inc, y += y_inc
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/dda.py`
  - الدالة: `draw_line_dda(canvas, p1, p2, color)`
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py`):
  1. **`draw_grid_dda(canvas, grid_w, grid_h)`**: رسم جميع خطوط الشبكة الرأسية والأفقية داخل ساحة اللعب (`24×18`).
  2. **`draw_hud(canvas, state)`**: رسم الخط الأفقي الفاصل بين شريط النقاط العلوي (`HUD`) وساحة اللعب.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **المميزات**: سهلة الفهم والتنفيذ وتعمل في جميع الاتجاهات.
- **العيوب**: تعتمد على القسمة والجمع العشري (`float`) ودالة التقريب `round()` في كل بكسل، مما يجعلها أبطأ قليلاً من Bresenham في الأنظمة القديمة، وقد يتراكم فيها خطأ تقريب طفيف للخطوط الطويلة جداً.
