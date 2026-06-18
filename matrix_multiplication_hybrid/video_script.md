# Guion de Presentación en Video: Multiplicación de Matrices Híbrida (MPI + OpenMP)

Este documento sirve como guía estructurada para la grabación del video explicativo del proyecto. El video ideal debe durar entre **5 y 8 minutos** y estar estructurado de la siguiente manera:

---

## Estructura del Video (Minuto a Minuto)

| Sección | Duración Aprox. | Contenido |
| :--- | :--- | :--- |
| **1. Introducción** | 0:00 - 1:00 | Saludo, presentación personal, objetivo del proyecto y explicación teórica rápida del modelo híbrido. |
| **2. Arquitectura de Solución** | 1:00 - 2:00 | Cómo se dividen los datos con MPI (Scatter/Bcast) y cómo trabaja OpenMP internamente por hilos. |
| **3. Explicación del Código** | 2:00 - 4:00 | Recorrido rápido de `matrix_mult.c` (MPI_Init, Scatter, Broadcast, la directiva OpenMP, Gather y MPI_Finalize). |
| **4. Demostración en Vivo** | 4:00 - 5:00 | Compilación (`build.ps1`) y ejecución en consola con diferentes hilos y procesos. |
| **5. Resultados y Análisis** | 5:00 - 6:30 | Mostrar y analizar las gráficas generadas y la tabla de rendimiento. Discutir Speedup y Eficiencia. |
| **6. Conclusiones y Cierre** | 6:30 - 7:30 | Resumen del aprendizaje, posibles mejoras futuras y despedida. |

---

## Guion Paso a Paso (Lo que puedes decir en voz alta)

### 1. Introducción y Concepto Teórico (Diapositiva o Rostro en cámara)
* **Qué decir:**
> *"Hola a todos. Mi nombre es [Tu Nombre] y hoy les voy a presentar mi proyecto para la materia de Programación Paralela y Distribuida. El objetivo del proyecto es resolver la multiplicación de matrices grandes (N x N) de manera eficiente utilizando un enfoque híbrido de programación paralela: **MPI** para el paso de mensajes entre múltiples procesos distribuidores y **OpenMP** para paralelismo multihilo en memoria compartida."*
> *"En los procesadores multinúcleo modernos, usar un único modelo puede quedarse corto: una arquitectura MPI pura añade sobrecarga de red innecesaria dentro de un mismo nodo, y OpenMP puro no puede escalar más allá de un nodo físico. Combinándolos de forma híbrida, distribuimos bloques grandes mediante procesos MPI y luego paralelizamos localmente utilizando hilos OpenMP, logrando la máxima eficiencia de nuestro hardware."*

### 2. Explicación del Algoritmo (Puedes mostrar un diagrama o el reporte PDF en pantalla)
* **Qué decir:**
> *"El flujo de datos de nuestra solución se divide en cuatro pasos:*
> *1. **Inicialización**: Se inicia el entorno MPI y el proceso raíz (Rank 0) genera las matrices A y B.*
> *2. **Distribución**: Distribuimos la matriz A en bloques de filas utilizando `MPI_Scatter` de forma que cada proceso MPI se encargue de una parte. La matriz B se transmite completa a todos los nodos con `MPI_Bcast`.*
> *3. **Computación paralela local**: Cada proceso multiplica su parte local de A por B. Aquí entra OpenMP: el bucle principal de multiplicación está decorado con directivas de paralelismo de hilos compartidos.*
> *4. **Recolección**: Usamos `MPI_Gather` para reunir las porciones calculadas en la matriz resultante C en el proceso raíz y finalmente verificamos la exactitud con un cálculo secuencial tradicional."*

### 3. Recorrido del Código (Muestra tu editor de código en `matrix_mult.c`)
* **Qué decir (y qué mostrar con el cursor):**
* *(Muestra los `#include <mpi.h>` y `#include <omp.h>` en las líneas de arriba).*
* *(Muestra la función `main` e `MPI_Init`)*:
> *"Aquí inicializamos el entorno MPI con `MPI_Init` y determinamos el identificador del proceso o rank y el número de procesos totales. El tamaño N de las matrices se lee desde la línea de comandos."*
* *(Desplázate a las funciones `MPI_Scatter` y `MPI_Bcast`)*:
> *"Usamos `MPI_Scatter` para repartir filas equitativas de A a cada proceso. Al mismo tiempo, hacemos un broadcast con `MPI_Bcast` de la matriz B."*
* *(Muestra la sección del bucle OpenMP)*:
> *"Esta es la sección crítica de cálculo. Usamos la directiva `#pragma omp parallel for collapse(2) schedule(static)` para colapsar los bucles de fila e iterar en paralelo repartiendo la carga en múltiples hilos compartidos. Declarar `double suma` localmente asegura que sea privada para cada hilo, evitando condiciones de carrera."*
* *(Muestra `MPI_Gather`)*:
> *"Una vez terminado el cálculo en paralelo por proceso, recolectamos los fragmentos en la matriz C usando `MPI_Gather`. El proceso 0 finaliza midiendo los tiempos con `MPI_Wtime` y validando que el resultado es correcto respecto a la multiplicación secuencial simple."*

### 4. Demostración Práctica (Abre la terminal en tu editor)
* **Qué hacer:**
1. Ejecuta el script de compilación: 
   ```powershell
   .\build.ps1
   ```
2. Ejecuta una prueba pequeña en consola, por ejemplo, con 2 procesos MPI y 4 hilos OpenMP para una matriz de 500x500:
   ```powershell
   $env:OMP_NUM_THREADS=4
   mpiexec -n 2 .\matrix_mult.exe 500 1
   ```
* **Qué decir:**
> *"Como pueden observar, el script compila el código en Windows utilizando GCC, enlazando la biblioteca `msmpi` de Microsoft MPI y activando el soporte `-fopenmp`. Al ejecutar con 2 procesos y 4 hilos, vemos que la verificación es exitosa y se imprimen los tiempos de ejecución."*

### 5. Resultados de Rendimiento (Muestra las gráficas generadas `performance_charts.png` y el PDF del reporte)
* **Qué decir:**
> *"Para analizar detalladamente la escalabilidad de nuestra solución híbrida, desarrollé un script automatizado en Python que ejecuta combinaciones de 1 a 4 procesos MPI, y de 1 a 8 hilos OpenMP. Aquí tenemos las gráficas resultantes:"*
> *- En la primera gráfica de **Tiempo de Ejecución**, observamos una reducción drástica del tiempo al incrementar los hilos y los procesos. El tiempo base secuencial cae considerablemente.*
> *- En la gráfica de **Speedup**, vemos la ganancia de velocidad del sistema. Configurar múltiples hilos OpenMP nos otorga un incremento lineal al inicio. Sin embargo, al pasar a 8 hilos por proceso en un entorno de hardware con núcleos limitados, la curva comienza a aplanarse debido al hiperprocesamiento (hyper-threading) y la contención de memoria.*
> *- En la gráfica de **Eficiencia**, confirmamos esto: la eficiencia es excelente (cercana al 80-90%) para pocos hilos, pero disminuye al sobrecargar el procesador con más hilos que núcleos físicos reales, debido al costo del cambio de contexto."*

### 6. Conclusiones (Muestra el apartado de Conclusiones en el Reporte PDF)
* **Qué decir:**
> *"Como conclusiones del proyecto:*
> *1. El modelo híbrido MPI + OpenMP permite aprovechar de manera equilibrada las capacidades de clústeres multinúcleo disminuyendo la sobrecarga de mensajería.*
> *2. El balance de carga utilizando directivas estáticas de OpenMP fue sumamente exitoso.*
> *3. Para trabajos futuros, se podría optimizar la multiplicación local usando multiplicación por bloques (tiling) para evitar fallos en la memoria caché L1/L2, o implementar comunicación colectiva no bloqueante con `MPI_Iscatter` y `MPI_Igather` para solapar el cómputo con la comunicación.*
> *Esto ha sido todo. Muchas gracias por su atención."*

---

## Consejos para la Grabación del Video

1. **Audio de buena calidad**: Graba en un espacio silencioso. Utiliza audífonos con micrófono si no tienes un micrófono dedicado.
2. **Zoom de Pantalla**: Si muestras el código en el editor, aumenta el zoom (Ctrl + '+') para que los textos de código y los resultados en terminal se lean con total claridad incluso en pantallas de baja resolución o celulares.
3. **Fluidez**: No te preocupes por equivocarte de vez en cuando; puedes pausar, tomar aire y continuar. Luego puedes recortar silencios y errores utilizando cualquier editor de video simple o simplemente grabar todo en una sola toma fluida usando una herramienta como **OBS Studio** o **Loom**.
