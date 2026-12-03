# Informe de Validación — OptiCompromise

**Asignatura:** Introducción al Análisis de Decisiones (IAD) · Facultad de Minas, Universidad Nacional de Colombia (Sede Medellín)  
**Versión evaluada:** Despliegue en https://opticompromise.vercel.app y suites automatizadas en `tests/`

---

## 1. Resumen ejecutivo

El motor de cálculo y el flujo completo de **OptiCompromise** fueron validados frente a:
1. **Los dos casos mínimos exigidos por la Opción 4** (un problema lineal biobjetivo del curso con soluciones verificadas y un problema con 2 objetivos y $\ge 4$ variables).
2. **Cuatro casos adicionales del catálogo del curso y extensiones MIP / 3D / 4 objetivos**, sumando los **6 ejercicios precargados** en la aplicación.
3. **Un caso nuevo formulado desde cero en producción** (continuo de 3 objetivos, 4 variables y restricciones $\le$, $\ge$, $=$) contrastado con solución independiente.
4. **La suite automatizada ejecutable desde raíz** (`python3 tests/run_all.py`: 74 pruebas Python de motor/validación/exportación y 22 pruebas Node de importación/reportes/pesos).

---

## 2. Validación de los casos mínimos y catálogo precargado

Cotejo entre los resultados devueltos por `POST /api/solve` sobre la matriz de pagos y compromisos ($L_1$, $L_2$, $L_\infty$) frente a los valores de referencia y la tabla publicada en el Manual de Usuario.

### 2.1 Caso mínimo 1 — Planificación de Celdas Fotovoltaicas
- **Origen académico:** Material de *Métodos para MO Continuo: Programación de compromiso*, Prof. Patricia Jaramillo Álvarez, IAD UNAL.
- **Dimensiones:** $2$ variables continuas ($0 \le x_1 \le 300$, $0 \le x_2 \le 200$), $2$ objetivos ($\max Z_1 = 1000 x_1 + 3000 x_2$, $\min Z_2 = x_1 + 2 x_2$), $2$ restricciones ($x_1 + x_2 \le 400$, $1000 x_1 + 3000 x_2 \ge 300\,000$). Pesos $w = (0{,}50,\; 0{,}50)$.
- **Archivo:** [`examples/01_celdas_fotovoltaicas.json`](../examples/01_celdas_fotovoltaicas.json) · [`ejercicios/01_celdas_fotovoltaicas.xlsx`](../ejercicios/01_celdas_fotovoltaicas.xlsx) · Prueba automatizada: [`api/tests/test_validation_clase15.py`](../api/tests/test_validation_clase15.py).

| Referencia / Métrica | Decisión $(x_1^*, x_2^*)$ | Objetivos $(Z_1, Z_2)$ | Distancia $D_p$ | Estado |
|---|---|---|---|---|
| **Ideal ($Z^*$) / Nadir aprox.** | — | $(800\,000{,}00;\; 200{,}00)$ / $(300\,000{,}00;\; 600{,}00)$ | — | `optimal` |
| **$L_1$ (Manhattan)** | $(0,\; 200)$ | $(600\,000{,}00;\; 400{,}00)$ | $0{,}4500$ | Coincide exacto |
| **$L_2$ (Euclidiana)** | $(0,\; 198{,}3607)$ | $(595\,081{,}97;\; 396{,}72)$ | $0{,}3201$ | Coincide exacto |
| **$L_\infty$ (Minimax)** | $(0,\; 190{,}9091)$ | $(572\,727{,}27;\; 381{,}82)$ | $0{,}2273$ | Coincide exacto |

---

### 2.2 Caso mínimo 2 — Problema del Transporte Multiobjetivo ($\ge 4$ variables)
- **Origen académico:** Talleres de *Formulación de problemas multiobjetivo*, *Introducción a análisis multiobjetivo* y cuaderno de apoyo `Problema_tte_MO_Compromiso.ipynb` (IAD UNAL).
- **Dimensiones:** $12$ variables continuas ($3$ orígenes $\times$ $4$ destinos), $2$ objetivos ($\min Z_1$ Costo total, $\min Z_2$ Riesgo global), $7$ restricciones ($3$ capacidades $\le$, $4$ demandas $=$). Pesos $w = (0{,}50,\; 0{,}50)$.
- **Archivo:** [`examples/02_problema_transporte.json`](../examples/02_problema_transporte.json) · [`ejercicios/02_problema_transporte.xlsx`](../ejercicios/02_problema_transporte.xlsx) · Prueba automatizada: [`api/tests/test_validation_transporte.py`](../api/tests/test_validation_transporte.py).

| Referencia / Métrica | Objetivos $(Z_1, Z_2)$ | Distancia $D_p$ | Estado |
|---|---|---|---|
| **Ideal ($Z^*$) / Nadir aprox.** | $(16\,800{,}00;\; 2\,600{,}00)$ / $(18\,500{,}00;\; 5\,700{,}00)$ | — | `optimal` |
| **$L_1$ (Manhattan)** | $(17\,400{,}00;\; 3\,600{,}00)$ | $0{,}3378$ | Coincide exacto |
| **$L_2$ (Euclidiana)** | $(17\,400{,}00;\; 3\,600{,}00)$ | $0{,}2391$ | Coincide exacto |
| **$L_\infty$ (Minimax)** | $(17\,382{,}32;\; 3\,661{,}88)$ | $0{,}1713$ | Coincide exacto |

---

### 2.3 Otros cuatro casos precargados del catálogo (incluye MIP y $\ge 3$ objetivos)

| Caso | Dimensión | Pesos $w$ | Ideal / Nadir aprox. | $L_1$ | $L_2$ | $L_\infty$ |
|---|---|---|---|---|---|---|
| **Producción de papel** ([`06_produccion_papel.json`](../examples/06_produccion_papel.json)) | $12$ cont., $2$ obj., $7$ rest. | $(0{,}50,\; 0{,}50)$ | $(27\,994{,}26;\; 30\,321{,}42)$ / $(43\,058{,}86;\; 16\,438{,}36)$ | $Z=(29\,127{,}87;\; 18\,073{,}87)$ · $D=0{,}4787$ | $Z=(35\,181{,}22;\; 23\,520{,}05)$ · $D=0{,}3419$ | $Z=(35\,279{,}13;\; 23\,607{,}92)$ · $D=0{,}2418$ |
| **Sostenibilidad 3D** ([`04_triobjetivo_3d.json`](../examples/04_triobjetivo_3d.json)) | $3$ obj. | $(0{,}3333,\; 0{,}3333,\; 0{,}3334)$ | $(260{,}00;\; 0{,}00;\; 300{,}00)$ / $(0{,}00;\; 280{,}00;\; 0{,}00)$ | $Z=(100{,}00;\; 100{,}00;\; 300{,}00)$ · $D=0{,}3241$ | $Z=(140{,}00;\; 120{,}00;\; 260{,}00)$ · $D=0{,}2146$ | $Z=(151{,}66;\; 116{,}67;\; 175{,}03)$ · $D=0{,}1389$ |
| **Producción mixta (MIP)** ([`03_mip_produccion.json`](../examples/03_mip_produccion.json)) | Cont. + $\mathbb{Z}$ + $\{0,1\}$, $2$ obj. | $(0{,}60,\; 0{,}40)$ | $(1\,350{,}00;\; 230{,}00)$ / $(750{,}00;\; 380{,}00)$ | $Z=(1\,350{,}00;\; 380{,}00)$ · $D=0{,}4000$ | $Z=(1\,165{,}38;\; 333{,}85)$ · $D=0{,}3328$ | $Z=(1\,110{,}00;\; 320{,}00)$ · $D=0{,}2400$ |
| **Flota eléctrica** ([`05_flota_vehiculos.json`](../examples/05_flota_vehiculos.json)) | Continuo ($6$ var.), $4$ obj., `pareto_seed=42` | $(0{,}30,\; 0{,}25,\; 0{,}25,\; 0{,}20)$ | $(2\,128\,255{,}81;\; 31\,500{,}00;\; 966{,}67;\; 487{,}97)$ / $(2\,350\,000{,}00;\; 24\,565{,}12;\; 1\,375{,}35;\; 475{,}00)$ | $Z=(2\,340\,594{,}06;\; 26\,405{,}94;\; 979{,}21;\; 487{,}97)$ · $D=0{,}4786$ | $Z=(2\,254\,763{,}43;\; 27\,466{,}06;\; 1\,230{,}04;\; 486{,}24)$ · $D=0{,}2777$ | $Z=(2\,246\,591{,}74;\; 27\,058{,}96;\; 1\,228{,}38;\; 486{,}43)$ · $D=0{,}1601$ |

---

## 3. Validación con caso nuevo independiente (3 objetivos)

Para comprobar que la aplicación generaliza fuera de los ejemplos precargados, se resolvió en vivo un problema continuo nuevo de $4$ variables ($x_1, x_2, x_3, x_4 \ge 0$), $3$ objetivos ($\max Z_1 = x_1$, $\max Z_2 = x_2$, $\min Z_3 = x_1 + x_2 + x_4$) y $3$ restricciones ($x_1 + x_2 + x_3 + x_4 = 10$, $x_4 \ge 1$, $x_2 \le 9$) con pesos $w = (0{,}50,\; 0{,}25,\; 0{,}25)$, contrastando contra solución analítica cerrada:

- **Ideal / Nadir aproximado:** $(9,\; 9,\; 1)$ / $(0,\; 0,\; 10)$, rangos $R = (9,\; 9,\; 9)$.
- **$L_1$:** $x^* = (9,\; 0,\; 0,\; 1)$, $Z = (9,\; 0,\; 10)$, $D_1 = 0{,}5000$ (logros $100\%,\; 0\%,\; 0\%$).
- **$L_2$:** $x^* = (7,\; 1,\; 1,\; 1)$, $Z = (7,\; 1,\; 9)$, $D_2 = 0{,}3333$ (logros $77{,}78\%,\; 11{,}11\%,\; 11{,}11\%$).
- **$L_\infty$:** $x^* = (5{,}4,\; 1{,}8,\; 1{,}8,\; 1)$, $Z = (5{,}4,\; 1{,}8,\; 8{,}2)$, $D_\infty = 0{,}2000$ (logros $60\%,\; 20\%,\; 20\%$).

Todos los valores coincidieron con el cálculo cerrado a tolerancia $\le 10^{-8}$, y el flujo incluyó descarga y reimportación fiel del libro `.xlsx`.

---

## 4. Pruebas automatizadas reproducibles

Todas las pruebas unitarias y de regresión del repositorio pueden ejecutarse con un único comando desde la raíz:

```bash
python3 tests/run_all.py
```

Cobertura automatizada incluida en [`tests/`](../tests/README.md):
- **Backend (`api/tests/`, 14 módulos / 74 pruebas):** validación de Celdas y Transporte, modelos IAD originales, sensibilidad, triobjetivo, estabilidad numérica y casos borde (rangos nulos, cotas abiertas, pesos cero, modelos infactibles y no acotados), regresiones de auditoría, catálogo `.json`/`.xlsx`, exportación Excel y PDF.
- **Frontend (`web/tests/`, 3 módulos / 22 pruebas):** importación estricta de `.xlsx` (fórmulas cacheadas, rechazo de fórmulas sin caché o con `#DIV/0!`, round-trip de los 6 casos, dominios binarios/enteros), parser algebraico, reescalado de pesos con pines `📌`, portapapeles HTML/Markdown y construcción de trazas de gráficos.
