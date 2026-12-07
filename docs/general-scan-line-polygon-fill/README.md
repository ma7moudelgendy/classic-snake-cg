# General Scan-Line Polygon Fill Algorithm (خوارزمية ملء المضلعات العامة ET / AET)

## 1. الهدف والفكرة الأساسية
على عكس المضلعات المحدبة، قد يقطع خط المسح الأفقي المضلع **المقعر (Concave)** أو المعقد في أكثر من نقطتين (4، 6، ... تقاطعات). لذلك تستخدم الخوارزمية العامة:
- **جدول الحواف (Edge Table - ET)**: لتنظيم كل الحواف غير الأفقية مرتبة حسب $y_{\min}$.
- **جدول الحواف النشطة (Active Edge Table - AET)**: للاحتفاظ بالحواف التي تقطع السطر الحالي $y$ فقط، وتحديث $x$ تدريجياً بإضافة مقلوب الميل ($1/m$) بدلاً من إعادة حساب التقاطع من الصفر.
- **قاعدة الزوجية (Even-Odd Parity Rule)**: بعد ترتيب التقاطعات تصاعدياً، نملأ الأزواج: $(x_0 \to x_1)$، $(x_2 \to x_3)$، وهكذا، ونترك الفراغات بين الأزواج (مثل التجويف المقعر) فارغة!

---

## 2. المعادلات والخطوات الرياضية (للمذاكرة)
لكل حافة غير أفقية بين النقطة السفلى $(x_{\text{low}}, y_{\text{min}})$ والنقطة العليا $(x_{\text{up}}, y_{\text{max}})$:
- نحفظ في `ET[y_min]` القيم التالية:
  - $y_{\max}$
  - $x_{\text{current}} = x_{\text{low}}$
  - $\text{inv\_slope} = \frac{1}{m} = \frac{x_{\text{up}} - x_{\text{low}}}{y_{\max} - y_{\min}}$

عند الانتقال من السطر $y$ إلى $y + 1$:
$$x_{\text{new}} = x_{\text{current}} + \frac{1}{m}$$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
1. Build Edge Table (ET) bucketed by y_min (skip horizontal edges)
2. Initialize AET = []
3. Loop y = y_min .. y_max - 1:
     ├── Add all edges from ET[y] into AET
     ├── Remove edges from AET where y_max <= y
     ├── Sort AET by x_current ascending
     ├── Pair AET[0..1], AET[2..3], ... and fill horizontal spans
     └── For each edge in AET: edge.x_current += edge.inv_slope
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/polygon_fill.py`
  - `_build_edge_table(vertices)`: بناء جدول الحواف `ET`.
  - `fill_general_polygon_scanline(canvas, vertices, color)`: تنفيذ `AET` وقاعدة الزوجية.
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py`):
  - **`_build_star_vertices`**: ينشئ مضلع **نجمة خماسية مقعرة** من 10 رؤوس (5 رؤوس خارجية و5 داخلية) — وهو مثال كلاسيكي لمضلع مقعر لا يمكن ملؤه بخوارزمية المضلعات المحدبة.
  - **`draw_hud`**: يرسم النجمة الخماسية الدوارة في منتصف شريط الـ `HUD`.
  - **`draw_bonus_food_midpoint_ellipse`**: يرسم نجمة خماسية تنبض وتدور داخل الـ `BonusFood` باستخدام `fill_general_polygon_scanline`.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **التكاملية (Coherence)**: استخدام `x += 1/m` بدلاً من إعادة حل معادلة الخط في كل سطر يوفر عمليات ضرب وقسمة كثيرة.
- **قاعدة الزوجية (Even-Odd Rule)**: هي السر في ترك التجاويف الداخلية فارغة تلقائياً.
