# Documento Técnico — OptiCompromise

**Asignatura:** Introducción al Análisis de Decisiones (IAD) · Facultad de Minas, Universidad Nacional de Colombia (Sede Medellín)  
**Opción del concurso:** Opción 4 — Programación de compromiso para problemas multiobjetivo continuos (con soporte adicional para variables enteras/binarias y $\ge 3$ objetivos)  
**Autores:** Fabián Andrés Hurtado Arango · Oscar David Arango García  
**Despliegue en producción:** https://opticompromise.vercel.app

---

## 1. Arquitectura general

OptiCompromise separa completamente la interfaz de usuario del motor matemático de optimización:

| Capa | Ubicación | Responsabilidad principal |
|---|---|---|
| **Frontend web** | `web/` (Next.js 15, React 18, TypeScript, Tailwind CSS) | Formulación en *Modo Tabla* y *Modo Algebraico* (`mathUtils.ts`), vista previa en LaTeX/KaTeX, importación estricta de libros `.xlsx` (SheetJS CE), control interactivo de pesos (`weights.ts`), gráficas 2D/3D/Radar/Región Factible/Sensibilidad (`Plotly.js`, `resultFigures.ts`, `weightSensitivity.ts`) y exportación cliente de gráficas PNG / portapapeles HTML y Markdown. |
| **API serverless** | `api/index.py` (FastAPI + Pydantic v2) | Validación estructural de modelos (`ModelDefinition`), caché LRU en memoria por estructura de modelo (`_STRUCTURE_CACHE`, capacidad `32`) para recalcular pesos sin re-barrer la frontera Pareto, rutas de solución (`/api/solve`, `/api/pareto`), catálogo (`/api/examples`) y exportadores (`/api/export/excel`, `/api/export/pdf`). |
| **Núcleo matemático** | `api/core/` (`payoff.py`, `compromise.py`, `pareto.py`, `sensitivity.py`, `schemas.py`) | Construcción matricial de restricciones, cálculo de matriz de pagos con desempate lexicográfico, normalización por rango y fallback degenerado, optimización de métricas $L_1$, $L_2$ y $L_\infty$, muestreo de frontera eficiente y barrido de sensibilidad en 21 puntos. |
| **Reportes** | `api/excel_export.py`, `api/pdf_export.py`, `api/report_images.py` | Generación de libros `.xlsx` multihoja (`openpyxl`) con hoja `Modelo` re-importable e imágenes embebidas (`Pillow`), y reportes paginados en PDF (`ReportLab` + fuentes DejaVu Sans). |

---

## 2. Alcance matemático y formulaciones implementadas

### 2.1 Modelo admitido
El motor resuelve modelos lineales y enteros mixtos (MIP) deterministas con $n \ge 1$ variables $x \in \mathbb{R}^n$ (donde cada componente $x_j$ puede declararse continua $\mathbb{R}$, entera $\mathbb{Z}$ o binaria $\{0,1\}$ con cotas $[l_j, u_j]$, admitiendo cotas abiertas $\pm\infty$), $q \ge 2$ funciones objetivo lineales:
$$\text{opt}_{k \in \{1,\dots,q\}} \; Z_k(x) = c_k^T x$$
sujetas a restricciones lineales $A_{\text{ub}} x \le b_{\text{ub}}$, $A_{\text{eq}} x = b_{\text{eq}}$ y vector de pesos normalizado $w \in [0,1]^q$ con $\sum_{i=1}^q w_i = 1$.

Las expresiones no lineales (productos entre variables, potencias, cocientes no constantes o funciones trascendentes) están explícitamente fuera del alcance del motor lineal/MIP y son rechazadas en validación.

### 2.2 Matriz de pagos, Punto Ideal y Nadir aproximado (`api/core/payoff.py`)
1. Cada objetivo $Z_k(x)$ se optimiza por separado mediante `solve_linprog_precise` (HiGHS con `primal_feasibility_tolerance = 1e-9`, `dual_feasibility_tolerance = 1e-9` y `mip_rel_gap = 0.0`).
2. **Desempate lexicográfico en óptimos alternativos:** cuando existen múltiples óptimos individuales para $Z_k^*$, fijar únicamente $Z_k(x) = Z_k^*$ permite elegir un punto que degrade artificialmente los demás criterios. Por ello el motor fija $c_k^T x = Z_k^*$ como restricción auxiliar y optimiza primero la suma escalada de los demás objetivos normalizados; si varios criterios se cancelan o con $q \ge 3$, aplica optimización lexicográfica secuencial sobre los objetivos restantes antes de poblar la fila $k$ de la matriz de pagos.
3. De la matriz $q \times q$ resultante:
   - **Punto Ideal ($Z^*$):** diagonal de la matriz ($Z_i^* = M_{i,i}$).
   - **Nadir aproximado ($Z_{\text{peor}}$):** peor valor observado por columna en la matriz de pagos (mínimo por columna si el criterio $i$ se maximiza; máximo si se minimiza).

### 2.3 Normalización por rango y tratamiento de rangos degenerados ($R_i = 0$)
Para comparar objetivos con unidades heterogéneas se define la brecha normalizada al ideal:
$$D_i(x) = \begin{cases} \dfrac{Z_i^* - Z_i(x)}{R_i}, & \text{si } Z_i \text{ se maximiza} \\[8pt] \dfrac{Z_i(x) - Z_i^*}{R_i}, & \text{si } Z_i \text{ se minimiza} \end{cases}$$
y el grado de logro porcentual $Z'_i(x) = 100 \cdot (1 - D_i(x))\;\%$.

Si el rango de la matriz de pagos $|Z_i^* - Z_{\text{peor},i}|$ es nulo o numérico de redondeo, el motor no divide por cero ni falla:
1. Evalúa el valor extremo adverso sobre toda la región factible para obtener un rango factible alternativo (`feasible_range`).
2. Si dicho rango factible sigue siendo nulo dentro de tolerancia, marca el criterio como constante (`constant`, con brecha $D_i = 0$).
3. Si el criterio no es acotado en sentido adverso, adopta escala unitaria (`unit`, $R_i = 1$) para conservar las magnitudes del problema.

### 2.4 Métricas de compromiso (`api/core/compromise.py`)
- **$L_1$ (Manhattan):** minimiza $\sum_{i=1}^q w_i (\alpha_i^T x + \beta_i)$ como LP o MILP en HiGHS. Si existen pesos $w_i = 0$, resuelve un desempate adicional fijando el valor óptimo de $L_1$ para evitar soluciones débilmente eficientes.
- **$L_\infty$ (Minimax / Chebyshev):** introduce una variable continua auxiliar $\lambda \ge 0$ y resuelve con HiGHS:
  $$\min \lambda \quad \text{s.a.} \quad w_i (\alpha_i^T x + \beta_i) \le \lambda \quad (i=1,\dots,q), \quad x \in \mathcal{F}$$
  usando reescalamiento automático (`lambda_scale`) ante pesos o rangos pequeños, seguido de un segundo paso con $\lambda = \lambda^*$ minimizando $\sum_i D_i(x)$ para asegurar eficiencia Pareto cuando el mínimo minimax tiene holgura.
- **$L_2$ (Euclidiana):** minimiza la suma de los cuadrados de las brechas ponderadas $\min_{x \in \mathcal{F}} \sum_{i=1}^q (w_i D_i(x))^2$.
  - **En modelos continuos:** utiliza `SLSQP` con escalamiento por potencias de dos en columnas continuas (`_continuous_column_scale`), múltiples puntos iniciales (incluyendo el punto medio entre $L_1$ y $L_\infty$), proyección en norma $L_1$ sobre el poliedro cuando hay deriva numérica de frontera, y **certificación dual mediante cota tangente lineal** (gradiente resuelto con HiGHS para verificar la brecha de Frank-Wolfe $\le \text{tol}$).
  - **En modelos MIP:** combina cortes externos tangenciales resueltos como MILP (`_refine_integer_qp`, acotación lineal tangencial sobre cada coordenada $t_i \ge d_i^2 + 2 d_i ((\alpha x + \beta)_i - d_i)$) con ramificación y acotación *Best-First Branch-and-Bound* sobre las variables enteras/binarias y pulido continuo en las hojas.

### 2.5 Frontera eficiente aproximada y reproducibilidad (`api/core/pareto.py`)
- Para $q = 2$ objetivos: barrido determinista uniforme de 21 vectores de pesos en $[0, 1]$, reutilizando las evaluaciones de sensibilidad cuando aplican.
- Para $q = 3$ objetivos: malla simplex determinista ($10$ pasos en continuo; $6$ pasos con enteros/binarios).
- Para $q \ge 4$ objetivos: combina vértices puros, centro equitativo $1/q$ y muestreo Dirichlet reproducible mediante `numpy.random.default_rng(model.pareto_seed)` (configurable desde el panel *Preferencias* cuando $q > 3$ y desde la hoja `Modelo`).
- En todos los casos se combinan puntos de $L_1$, $L_2$ y $L_\infty$, se filtran soluciones dominadas (`is_dominated`) y se deduplica por cercanía normalizada (`1e-5`). En modelos MIP, los cálculos de Pareto utilizan presupuestos fijos de nodos y holgura temporal por punto (`max_nodes = 40`, `max_seconds = 12.0`) para favorecer la reproducibilidad; en despliegues *serverless* con límite HTTP de `60 s` por solicitud, instancias combinatorias grandes o ráfagas concurrentes pueden requerir reducir los puntos de frontera o ejecutar el motor en entorno local.

---

## 3. Estados del solver, tolerancias y validaciones

- **Estados globales (`SolveResponse.status`):**
  - `optimal`: las tres métricas $L_1$, $L_2$ y $L_\infty$ obtienen solución factible y certifican optimalidad dentro de tolerancias.
  - `partial`: alguna métrica entrega una solución factible pero no logra cerrar el certificado de optimalidad dentro del presupuesto de nodos/tiempo (marcada por métrica como `feasible_suboptimal`), o falla una métrica individual manteniendo válidas las demás.
  - HTTP `400`: modelo **infactible** o **no acotado**, detectado antes del compromiso en la fase de matriz de pagos (incluyendo sondeo específico de no acotación en MIP cuando HiGHS reporta dual infactible).
- **Tolerancias principales:** factibilidad estricto-relativa `1e-8` / `1e-9` en poliedros (`is_feasible`), integridad discreta `1e-5` en limpieza y `1e-7` en verificación, y verificación de dominancia `1e-6`.
- **Importación `.xlsx`:** valida encabezados requeridos (`Seccion`, `Nombre`, `Tipo_o_Sentido`, `Min_o_RHS`, `Max_o_Peso`), rechaza fórmulas sin valor cacheado o con errores de Excel (`#DIV/0!`, `#REF!`, etc.) citando la celda exacta, soporta encabezados acentuados y conserva descripciones vacías explícitas.

---

## 4. Declaración de uso de Inteligencia Artificial

En el desarrollo de **OptiCompromise** se emplearon herramientas de inteligencia artificial como apoyo técnico, con revisión, verificación matemática y pruebas ejecutadas por los autores:

- **Antigravity / Gemini:** apoyo en diseño de arquitectura backend/frontend, implementación del núcleo matemático (`api/core/`), pruebas unitarias y de regresión (`api/tests/`), exportador PDF, automatización de scripts de documentación (`scripts/build_manual_pdf.py`) y auditorías técnicas del sistema.
- **OpenAI Codex:** apoyo en el inventario y transcripción de casos académicos compatibles en `docs/`, diseño e implementación de componentes de interfaz en `web/components/cockpit/` (incluyendo `MethodGuide`, accesibilidad y pruebas en `web/tests/`) y comprobaciones de navegador/producción.
