# Midpoint Circle Algorithm (خوارزمية نقطة المنتصف لرسم الدائرة)

## 1. الهدف والفكرة الأساسية
تستغل خوارزمية **Midpoint Circle** **التماثل الثماني (8-Way Symmetry)** للدائرة؛ يكفي حساب نقاط ثُمن واحد فقط (من $x=0$ إلى $x=y$ في الربع الأول)، ثم عكس كل نقطة إلى 7 مواضع أخرى متماثلة، باستخدام حسابات أعداد صحيحة فقط.

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
دالة الدائرة:
$$f_{\text{circle}}(x, y) = x^2 + y^2 - r^2$$

1. **نقطة البداية**: $(x_0, y_0) = (0, r)$
2. **معامل القرار الابتدائي**:
   $$p_0 = 1 - r$$
3. عند كل خطوة $x \leftarrow x + 1$ (طالما $x < y$):
   - **إذا كان $p < 0$**: نقطة المنتصف داخل الدائرة، نختار البكسل العلوي $(x+1, y)$:
     $$p_{\text{next}} = p + 2x + 1$$
   - **إذا كان $p \ge 0$**: نقطة المنتصف خارج الدائرة، ننزل خطوة في $y$ لنختار $(x+1, y-1)$:
     $$y \leftarrow y - 1$$
     $$p_{\text{next}} = p + 2(x - y) + 1$$
4. **النقاط الثماني المتماثلة** حول المركز $(x_c, y_c)$:
   $$(x_c \pm x, y_c \pm y) \quad \text{و} \quad (x_c \pm y, y_c \pm x)$$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
Start (center, radius)
  ├── x = 0, y = radius, p = 1 - radius
  ├── plot_8_symmetric(x, y) [or fill 4 horizontal spans]
  └── While x < y:
        ├── x += 1
        ├── if p < 0: p += 2*x + 1
        ├── else: y -= 1; p += 2*(x - y) + 1
        └── plot_8_symmetric(x, y) [or fill 4 horizontal spans]
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/midpoint_circle.py`
  - `draw_circle_midpoint(canvas, center, radius, color)`: رسم محيط الدائرة فقط.
  - `draw_filled_circle_midpoint(canvas, center, radius, color)`: ملء الدائرة برسم خطوط أفقية بين الأزواج المتماثلة.
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py` و `hermite.py`):
  1. **`draw_food_midpoint_circle`**: رسم الأكل العادي (دائرة ممتلئة + إطار خارجي).
  2. **`draw_snake_head_midpoint_circle`**: رسم رأس الثعبان الدائري.
  3. **`draw_cubic_hermite`**: تُستخدم كفرشاة دائرية لإعطاء سُمك ناعم لمنحنيات انعطاف الثعبان.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **لماذا نرسم الدائرة الممتلئة بالـ Spans الأفقية؟** لتجنب رسم دوائر متداخلة أصغر قد تترك بكسلات فارغة بالداخل.
- التماثل الثماني يقلل الحسابات إلى $\frac{1}{8}$ من المحيط فقط.
