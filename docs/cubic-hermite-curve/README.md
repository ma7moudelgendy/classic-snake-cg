# Cubic Hermite Curve Algorithm (منحنى هيرميت التكعيبي)

## 1. الهدف والفكرة الأساسية
منحنى **Cubic Hermite** هو منحنى تكعيبي بارامتري ($t \in [0, 1]$) يُعرَّف بدلالة **نقطتي النهاية** ($P_0, P_1$) و**متجهي المماس (Tangents)** عندهما ($R_0, R_1$). ميزة Hermite الأساسية أنه يعطينا تحكماً مباشراً في اتجاه الدخول والخروج عند النقاط، مما يضمن اتصالاً ناعماً ($C^1$ Continuity).

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
معادلة المنحنى بدلالة دوال الأساس (Hermite Basis Functions):
$$P(t) = h_{00}(t)\,P_0 + h_{10}(t)\,R_0 + h_{01}(t)\,P_1 + h_{11}(t)\,R_1, \quad t \in [0, 1]$$

حيث دوال الأساس الأربعة هي:
$$h_{00}(t) = 2t^3 - 3t^2 + 1$$
$$h_{01}(t) = -2t^3 + 3t^2$$
$$h_{10}(t) = t^3 - 2t^2 + t$$
$$h_{11}(t) = t^3 - t^2$$

تحقق عند الأطراف:
- عند $t = 0$: $P(0) = P_0$ والمماس $P'(0) = R_0$.
- عند $t = 1$: $P(1) = P_1$ والمماس $P'(1) = R_1$.

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
Start (p0, p1, r0, r1, thickness)
  ├── Calculate steps based on chord length & tangent magnitudes
  ├── prev_pt = p0
  └── Loop i = 0 .. steps:
        ├── t = i / steps
        ├── cur_pt = compute_cubic_hermite_point(p0, p1, r0, r1, t)
        ├── draw_filled_circle_midpoint(cur_pt, thickness // 2)
        ├── draw_line_bresenham(prev_pt, cur_pt)
        └── prev_pt = cur_pt
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/hermite.py`
  - `compute_cubic_hermite_point(p0, p1, r0, r1, t)`: حساب النقطة على المنحنى عند $t$.
  - `draw_cubic_hermite(canvas, p0, p1, r0, r1, color, thickness)`: رسم المنحنى متصلاً وبسُمك مطابق لجسم الثعبان.
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py` و `cg_snake/model/snake.py`):
  1. **`Snake.get_corner_indices()`**: يكتشف كل خلية يحدث فيها انعطاف بزاوية 90° في جسم الثعبان.
  2. **`GameRenderer.draw_turn_hermite(...)`**:
     - $P_0$: منتصف المسافة بين الخلية السابقة والزاوية (نقطة الدخول).
     - $P_1$: منتصف المسافة بين الزاوية والخلية التالية (نقطة الخروج).
     - $R_0$: متجه المماس الداخل باتجاه الزاوية $(P_{\text{curr}} - P_{\text{prev}}) \times 0.9$.
     - $R_1$: متجه المماس الخارج من الزاوية $(P_{\text{next}} - P_{\text{curr}}) \times 0.9$.
     - وبذلك يتحول كل انعطاف حاد في جسم الثعبان إلى قوس ناعم متصل بسلاسة.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **الفرق بين Hermite و Bézier**: Hermite يستخدم نقطتي طرف + **مماسين** ($P_0, P_1, R_0, R_1$)، بينما Bézier يستخدم نقاط تحكم هندسية بدون حساب مماسات مباشرة.
- **مجموع $h_{00}(t) + h_{01}(t) = 1$** دائماً لأي قيمة $t$.
