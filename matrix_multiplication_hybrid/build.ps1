# Script de compilación para la multiplicación de matrices híbrida en Windows.
# Utiliza MS-MPI y GCC con OpenMP.

$MpiInc = "C:\Program Files (x86)\Microsoft SDKs\MPI\Include"
$MpiLib = "C:\Program Files (x86)\Microsoft SDKs\MPI\Lib\x64"

Write-Host "Compilando matrix_mult.c..." -ForegroundColor Cyan

# Comando de compilación
& gcc -o matrix_mult.exe matrix_mult.c -I$MpiInc -L$MpiLib -lmsmpi -fopenmp -O3

if ($LASTEXITCODE -eq 0) {
    Write-Host "Compilación exitosa. Se ha creado el ejecutable 'matrix_mult.exe'." -ForegroundColor Green
} else {
    Write-Host "Error durante la compilación. Verifica que MS-MPI y GCC estén correctamente instalados." -ForegroundColor Red
    exit $LASTEXITCODE
}
