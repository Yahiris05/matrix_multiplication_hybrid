/**
 * @file matrix_mult.c
 * @brief Multiplicación de matrices grandes utilizando un enfoque híbrido MPI + OpenMP.
 *
 * Asignatura: Programación Paralela y Distribuida
 *
 * Funcionamiento:
 * 1. El proceso raíz (Rank 0) inicializa dos matrices cuadradas A y B de tamaño N x N.
 * 2. Se divide la matriz A por filas (bloques) y se distribuye a todos los procesos mediante MPI_Scatter.
 * 3. Se transmite la matriz B completa a todos los procesos mediante MPI_Bcast.
 * 4. Cada proceso calcula su porción de la matriz C (sub_C = sub_A * B).
 *    Esta multiplicación se paraleliza de forma interna utilizando OpenMP con múltiples hilos.
 * 5. Se recolectan los resultados parciales en el proceso raíz mediante MPI_Gather.
 * 6. El proceso raíz opcionalmente verifica los resultados y reporta el tiempo transcurrido.
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <mpi.h>
#include <omp.h>
#include <math.h>

#define EPSILON 1e-9

// Función para inicializar una matriz con números aleatorios double [0, 10]
void inicializar_matriz(double *matriz, int filas, int columnas) {
    for (int i = 0; i < filas * columnas; i++) {
        matriz[i] = ((double)rand() / RAND_MAX) * 10.0;
    }
}

// Función para inicializar una matriz con ceros
void inicializar_matriz_cero(double *matriz, int filas, int columnas) {
    for (int i = 0; i < filas * columnas; i++) {
        matriz[i] = 0.0;
    }
}

// Multiplicación secuencial de matrices para verificación
void multiplicar_secuencial(double *A, double *B, double *C, int N) {
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            double suma = 0.0;
            for (int k = 0; k < N; k++) {
                suma += A[i * N + k] * B[k * N + j];
            }
            C[i * N + j] = suma;
        }
    }
}

int main(int argc, char **argv) {
    int rank, num_procs;
    int N = 800; // Tamaño por defecto de la matriz N x N
    int verificar = 1; // Bandera para verificar correctitud

    // Inicialización del entorno MPI
    MPI_Init(&argc, &argv);
    MPI_Comm_size(MPI_COMM_WORLD, &num_procs);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);

    // Leer el tamaño N desde la línea de comandos si se proporciona
    if (argc > 1) {
        N = atoi(argv[1]);
    }
    // Leer opción de verificación
    if (argc > 2) {
        verificar = atoi(argv[2]);
    }

    // Asegurarse de que N sea divisible por el número de procesos
    if (N % num_procs != 0) {
        if (rank == 0) {
            fprintf(stderr, "Error: El tamaño de la matriz N (%d) debe ser divisible por el número de procesos MPI (%d).\n", N, num_procs);
        }
        MPI_Finalize();
        return EXIT_FAILURE;
    }

    int filas_por_proc = N / num_procs;

    double *A = NULL;
    double *B = NULL;
    double *C = NULL;
    double *sub_A = NULL;
    double *sub_C = NULL;

    // Reservar memoria local para cada proceso
    sub_A = (double *)malloc(filas_por_proc * N * sizeof(double));
    B = (double *)malloc(N * N * sizeof(double));
    sub_C = (double *)malloc(filas_por_proc * N * sizeof(double));

    if (sub_A == NULL || B == NULL || sub_C == NULL) {
        fprintf(stderr, "Proceso %d: Error reservando memoria local.\n", rank);
        MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE);
    }

    // El proceso 0 reserva memoria para las matrices completas
    if (rank == 0) {
        A = (double *)malloc(N * N * sizeof(double));
        C = (double *)malloc(N * N * sizeof(double));
        if (A == NULL || C == NULL) {
            fprintf(stderr, "Proceso 0: Error reservando memoria para las matrices completas.\n");
            MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE);
        }

        // Semilla para reproducibilidad
        srand(42);
        inicializar_matriz(A, N, N);
        inicializar_matriz(B, N, N);
        inicializar_matriz_cero(C, N, N);
        
        printf("--- Multiplicación de Matrices Híbrida MPI + OpenMP ---\n");
        printf("Dimensiones de la matriz: %d x %d\n", N, N);
        printf("Número de procesos MPI: %d\n", num_procs);
        printf("Filas por proceso MPI: %d\n", filas_por_proc);
        
        // Determinar e imprimir el número máximo de hilos OpenMP
        int max_hilos = omp_get_max_threads();
        printf("Hilos OpenMP por proceso: %d (maximo configurado)\n", max_hilos);
    }

    // Sincronizar antes de iniciar el tiempo
    MPI_Barrier(MPI_COMM_WORLD);
    double t_inicio = MPI_Wtime();

    // 1. Distribuir filas de la matriz A
    MPI_Scatter(A, filas_por_proc * N, MPI_DOUBLE, sub_A, filas_por_proc * N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    // 2. Transmitir la matriz B a todos los procesos
    MPI_Bcast(B, N * N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    // Medir el tiempo solo del cálculo
    double t_calc_inicio = MPI_Wtime();

    // 3. Multiplicación de matrices paralelizada con OpenMP dentro de cada proceso
    // Colapsamos los dos bucles externos para mayor granularidad y mejor distribución
    #pragma omp parallel for collapse(2) schedule(static)
    for (int i = 0; i < filas_por_proc; i++) {
        for (int j = 0; j < N; j++) {
            double suma = 0.0;
            for (int k = 0; k < N; k++) {
                suma += sub_A[i * N + k] * B[k * N + j];
            }
            sub_C[i * N + j] = suma;
        }
    }

    double t_calc_fin = MPI_Wtime();
    double t_calc_local = t_calc_fin - t_calc_inicio;

    // 4. Recolectar resultados de los procesos
    MPI_Gather(sub_C, filas_por_proc * N, MPI_DOUBLE, C, filas_por_proc * N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    // Sincronizar antes de finalizar el tiempo total
    MPI_Barrier(MPI_COMM_WORLD);
    double t_fin = MPI_Wtime();
    double t_total = t_fin - t_inicio;

    // Obtener los tiempos máximos y mínimos de cálculo entre todos los procesos
    double t_calc_max, t_calc_min;
    MPI_Reduce(&t_calc_local, &t_calc_max, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    MPI_Reduce(&t_calc_local, &t_calc_min, 1, MPI_DOUBLE, MPI_MIN, 0, MPI_COMM_WORLD);

    // El proceso 0 verifica resultados y reporta
    if (rank == 0) {
        int verificado = -1;
        if (verificar) {
            printf("Verificando resultados con multiplicación secuencial...\n");
            double *C_seq = (double *)malloc(N * N * sizeof(double));
            if (C_seq == NULL) {
                printf("Error al reservar memoria para verificación.\n");
                verificado = 0;
            } else {
                multiplicar_secuencial(A, B, C_seq, N);
                
                // Comparar resultados
                verificado = 1;
                for (int i = 0; i < N * N; i++) {
                    if (fabs(C[i] - C_seq[i]) > EPSILON) {
                        verificado = 0;
                        printf("Divergencia encontrada en el indice %d: Hibrido = %f, Secuencial = %f\n", i, C[i], C_seq[i]);
                        break;
                    }
                }
                free(C_seq);
            }

            if (verificado) {
                printf("VERIFICACIÓN EXITOSA: Los resultados coinciden con la ejecución secuencial.\n");
            } else {
                printf("VERIFICACIÓN FALLIDA: Los resultados difieren.\n");
            }
        }

        // Imprimir resultados de tiempo
        printf("\nResultados de tiempo:\n");
        printf("Tiempo total (incluyendo comunicacion): %.6f segundos\n", t_total);
        printf("Tiempo maximo de calculo local:        %.6f segundos\n", t_calc_max);
        printf("Tiempo minimo de calculo local:        %.6f segundos\n", t_calc_min);
        
        // Imprimir una línea de formato especial para ser capturada fácilmente por scripts
        // RESULT|N|procesos|hilos|tiempo_total|tiempo_calc_max|verificado
        int hilos_actuales = 1;
        #pragma omp parallel
        {
            #pragma omp single
            hilos_actuales = omp_get_num_threads();
        }
        printf("RESULT|%d|%d|%d|%.6f|%.6f|%d\n", N, num_procs, hilos_actuales, t_total, t_calc_max, verificado);

        free(A);
        free(C);
    }

    // Liberar memoria
    free(sub_A);
    free(B);
    free(sub_C);

    MPI_Finalize();
    return EXIT_SUCCESS;
}
