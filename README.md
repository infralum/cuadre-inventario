# Cuadre de inventario

Compara el stock que dice el sistema con lo contado en bodega y genera un Excel con las diferencias.

## Uso

```
pip install -r requirements.txt
python cuadre.py ejemplos/sistema.csv ejemplos/bodega.csv
```

```
7 productos revisados, 4 con diferencias
  P001     Cable de red 2 m         -2  Falta
  P003     Teclado USB              +2  Sobra
  P006     Cargador 12V             -9  Solo en sistema
  P007     Adaptador HDMI           +4  Solo en bodega
Informe guardado en cuadre.xlsx
```

Los dos archivos son CSV con las columnas `codigo`, `nombre` y `cantidad`. Si un código aparece más de una vez, por ejemplo porque está en dos estantes, suma las cantidades.

Los datos de `ejemplos` son inventados.

## Pruebas

```
python -m unittest
```
