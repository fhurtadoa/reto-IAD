# Guía de la interfaz actual

## Formular un modelo

1. Al abrir la aplicación aparece la pantalla de bienvenida con el formulario en blanco en **Formular** para ingresar un ejercicio desde cero. Para empezar rápidamente, puedes formular en **Modo Tabla** (`+ Añadir`) o **Modo Algebraico**, pulsar **Cargar ejercicio** para abrir un libro `.xlsx` oficial (por ejemplo, desde [`ejercicios/`](../ejercicios/) o el Excel de resultados descargado de **Explorar resultados**), o abrir cualquiera de los 6 casos precargados desde **Ejemplos** en la barra inferior. Para empezar otro ejercicio desde cero en cualquier momento, pulsa **Nuevo modelo**; para armar tu propio libro Excel, pulsa **Obtener plantilla (.xlsx)**, diligencia la hoja **Modelo** y ábrelo con **Cargar ejercicio**. Para docentes y monitores, las instrucciones detalladas de columnas y personalización están dentro de la hoja **`Guia_Docente`** del propio Excel de plantilla.
2. En **Formular**, define las variables (tipo continua ℝ, entera ℤ o binaria {0,1} y cotas), agrega dos o más objetivos (Max/Min) y registra las restricciones con `≤`, `≥` o `=`.
3. Puedes editar coeficientes en **Modo Tabla** o escribir ecuaciones directamente en **Modo Algebraico**. **Resolver**, **Aplicar Ecuaciones y Resolver** y el cambio a otra vista aplican el borrador si las ecuaciones son válidas. Al pulsar **Resolver** o **Aplicar Ecuaciones y Resolver**, aparece un aviso flotante efímero que confirma el cálculo y sugiere ir a **Explorar resultados** para ver la frontera de Pareto y las métricas sin interrumpir tu edición. Si hay errores, el texto se conserva y se indica qué corregir. Si las cotas son incompatibles, vuelve a **Modo Tabla** para corregirlas con el borrador pendiente y luego aplica las ecuaciones. El nombre, la descripción y la fuente se desbloquean al aplicar o descartar el borrador. Puedes usar **Descartar borrador** para recuperar el texto del modelo aplicado. Cada ecuación determina las variables presentes. **Modo Tabla** permite editar tipos y cotas.
4. Si el modelo es infactible, revisa qué restricciones y cotas son incompatibles. Si está no acotado, revisa qué objetivo puede mejorar indefinidamente. Cuando una edición invalida un ejercicio que ya resolviste, usa **Restaurar último modelo válido** para recuperar su formulación y pesos.

## Explorar e interpretar

1. En **Preferencias**, escribe un peso (admite coma o punto decimal) o usa su deslizador. Pulsa **📌 Fijar peso** para conservar su valor al ajustar los demás. Si solo queda un peso libre, toma el valor necesario para que la suma sea 1. **Igualar pesos** asigna el mismo valor a todos. Si hay un peso fijado incompatible, desbloquéalo antes de igualar.
2. En **Explorar resultados**, identifica en **Objetivos 2D** el punto ideal, el nadir aproximado, las curvas de isodistancia, la zona factible y las tres soluciones. Abre **Guía de curvas de isodistancia** para leer qué representa cada forma. Elige **Región Factible** cuando haya dos variables (incluyendo malla discreta MIP) o **Espacio 3D** y **Radar (% Logro)** cuando existan tres o más objetivos.
3. En modelos de dos objetivos, abre **Sensibilidad de pesos** para comparar la desviación al ideal de $L_1$, $L_2$ y $L_\infty$ en 21 pesos entre 0 y 1. La línea punteada sigue el peso seleccionado y los marcadores grandes muestran el último cálculo del motor.
4. En **Comparación de soluciones** y **Valores de las variables**, revisa qué gana y qué cede cada métrica y traduce los valores óptimos de las variables a decisiones concretas.
5. En **Ver método**, usa el índice para saltar a *Referencias*, *Normalización* o *Métricas*. La matriz de pagos incluye el ideal y el nadir aproximado como referencias, junto con el desplegable **Consultar matriz de pagos normalizada** y la comparación de distancias para $L_1$, $L_2$ y $L_\infty$.

## Copiar y descargar resultados

**Copiar para informe**, al inicio de **Explorar resultados** junto a **Excel (.xlsx)** y **PDF**, lleva al portapapeles los pesos, la matriz de pagos, el ideal y el nadir, las distancias y los valores por objetivo y variable. Al pegar, un editor puede usar las tablas en HTML o el texto en Markdown.

- **Excel (.xlsx)** reúne la ficha del modelo, la matriz de pagos, L₁, L₂ y L∞, los valores y brechas por objetivo y las muestras Pareto cuando existen. Cada gráfica se incrusta en su propia hoja. La hoja **Modelo** se puede volver a abrir con **Cargar ejercicio**. La aplicación asigna el dominio [0, 1] a las binarias al cargar el archivo.
- **PDF (.pdf)** presenta la identificación, la formulación matemática, las tablas de resultados y las gráficas con sus leyendas.
- Ambos incluyen la proyección 2D con Pareto e isodistancias cuando aplican, la región de decisiones si hay dos variables, la sensibilidad si hay dos objetivos, y las vistas 3D y radar a partir de tres objetivos. Las gráficas se incluyen aunque no hayas abierto sus pestañas. La aplicación y el informe identifican las imágenes que no se pudieron generar.

Al abrir una pestaña nueva, la aplicación inicia limpia en la sección **Formular** con el mensaje de bienvenida; al recargar la misma pestaña, conserva el modelo y avance de esa sesión (pulsa **Nuevo modelo** si deseas volver a blanco). En el pie de página están los manuales, el selector **Ejemplos** con los casos precargados del curso y la autoría del proyecto. Si un archivo o ejemplo falla al cargar, la alerta conserva el modelo y la sección abiertos.

| Concepto | Lectura |
|---|---|
| Ideal | Vector con el mejor valor de cada objetivo, calculado por separado. |
| Nadir aproximado | Peor valor de cada criterio entre las filas de la matriz de pagos. |
| Logro | 100 % en el ideal. Con rango de pagos positivo, corresponde 0 % al peor valor de pagos y un logro negativo a un desempeño peor. |
| Frontera aproximada | Alternativas de la muestra para las que ninguna otra de la muestra mejora un criterio sin empeorar otro. |
| $L_1$ / $L_2$ / $L_\infty$ | Suma de brechas ponderadas, raíz de la suma de los cuadrados de las brechas ya ponderadas y mayor brecha ponderada, respectivamente. |
| Resultado parcial | Alguna métrica quedó sin verificación de optimalidad. Si existe un candidato factible, la aplicación lo identifica como tal. |

## Capturas del recorrido

**Explorar resultados en escritorio.** El espacio de objetivos muestra la región proyectada, el ideal, el nadir, las muestras del barrido de Pareto y las tres soluciones. Las preferencias se pueden modificar sin abandonar el gráfico.

![Gráfico de Celdas y los deslizadores de preferencias](capturas/opticompromise-escritorio.jpg)

**Ver método.** La matriz de pagos muestra qué se consigue al optimizar cada criterio por separado. Debajo se usa el rango de referencia para comparar unidades distintas.

![Vista de método y matriz de pagos del ejercicio de Celdas](capturas/opticompromise-metodo.jpg)

**Modelo triobjetivo.** Selecciona **Espacio 3D** para girar el gráfico y ver la relación entre los tres criterios.

![Espacio 3D del modelo Sostenibilidad](capturas/opticompromise-3d.jpg)

[Vista móvil de 390 px después de usar Ir al gráfico](capturas/opticompromise-movil.jpg)
