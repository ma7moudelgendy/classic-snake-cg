# 2D Homogeneous Geometric Transformations (التحويلات الهندسية المتجانسة ثنائية الأبعاد)

## 1. الهدف والفكرة الأساسية
في الإحداثيات المتجانسة (Homogeneous Coordinates)، نمثل النقطة $(x, y)$ بمتجه ثلاثي $\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}$، مما يسمح بتمثيل **جميع التحويلات الهندسية الخمسة** (بما فيها النقل Translation الذي لا يمكن تمثيله بمصفوفة $2\times2$) باستخدام **مصفوفات $3 \times 3$**، وبالتالي دمج عدة تحويلات في مصفوفة واحدة عبر ضرب المصفوفات!

---

## 2. المصفوفات الأساسية (للمذاكرة)

1. **النقل (Translation)** بمقدار $(t_x, t_y)$:
   $$T(t_x, t_y) = \begin{bmatrix} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{bmatrix}$$

2. **التحجيم (Scaling)** بمقدار $(s_x, s_y)$:
   $$S(s_x, s_y) = \begin{bmatrix} s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

3. **الدوران (Rotation)** بزاوية $\theta$:
   $$R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

4. **الانعكاس (Reflection)**:
   - حول محور $X$: $\text{diag}(1, -1, 1)$
   - حول محور $Y$: $\text{diag}(-1, 1, 1)$
   - حول نقطة الأصل: $\text{diag}(-1, -1, 1)$

5. **القص (Shearing)** بمقدار $(sh_x, sh_y)$:
   $$SH(sh_x, sh_y) = \begin{bmatrix} 1 & sh_x & 0 \\ sh_y & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

6. **تركيب التحويلات (Composition)**:
   تطبيق $M_1$ ثم $M_2$ ثم $M_3$ على النقطة $P$:
   $$P' = (M_3 \cdot M_2 \cdot M_1) \cdot P$$

---

## 3. تدفق التنفيذ (Algorithm Flow)
```text
1. Define shape vertices in local origin (0, 0)
2. Build transform chain via compose_transforms(Scale, Shear/Reflect, Rotate, Translate)
3. Multiply 3x3 matrices into single composite matrix M
4. Transform each vertex: P' = M * P
5. Pass transformed screen Points to Polygon Fill / Line rasterizer
```

---

## 4. الربط بالكود الفعلي في اللعبة
- **ملف الخوارزمية**: `cg_snake/graphics/transformations.py`
  - `translation_matrix`, `scaling_matrix`, `rotation_matrix`, `reflection_matrix`, `shearing_matrix`
  - `multiply_matrices`, `compose_transforms`, `apply_transform`, `transform_polygon`
- **أين تُستخدم في اللعبة؟** (`cg_snake/rendering/game_renderer.py`):
  1. **Translation + Rotation**:
     - `draw_snake_tail_convex`: تدوير مثلث الذيل ليتجه نحو الجسم ثم نقله لمركز خلية الذيل.
     - `draw_hud`: تدوير ونقل النجمة الخماسية في الـ HUD.
  2. **Scaling + Rotation + Translation**:
     - `draw_bonus_food_midpoint_ellipse`: تكبير وتصغير (نبض) وتدوير النجمة داخل الـ `BonusFood`.
  3. **Reflection**:
     - `draw_snake_tongue_parametric`: عكس الطرف العلوي للسان الثعبان حول محور $X$ عبر `reflection_matrix("x")` لإنتاج الفرع السفلي المتماثل.
  4. **Shearing**:
     - `draw_food_midpoint_circle`: إمالة ورقة التفاحة بزاوية طبيعية عبر `shearing_matrix(shx=0.35, shy=0.0)` ثم نقلها أعلى الدائرة.

---

## 5. نقاط مهمة للمذاكرة والامتحان
- **لماذا نستخدم الإحداثيات المتجانسة؟** لتوحيد كل التحويلات (خصوصاً النقل Translation) في عملية ضرب مصفوفات $3\times3$ واحدة.
- **الترتيب مهم جداً**: ضرب المصفوفات غير إبدالي ($R \cdot T \ne T \cdot R$)؛ دائماً ننفذ التحجيم/القص/الدوران حول نقطة الأصل أولاً ثم النقل (Translation) إلى الموقع النهائي.
