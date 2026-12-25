import argparse
import csv
import sys

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

COLORES = {"Falta": "F8CBAD", "Sobra": "FFE699", "Solo en sistema": "D9D9D9", "Solo en bodega": "D9D9D9"}


def leer(ruta):
    productos = {}
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        for n, fila in enumerate(csv.DictReader(f), start=2):
            try:
                codigo = fila["codigo"].strip().upper()
                cantidad = int(fila["cantidad"])
            except KeyError as error:
                raise ValueError(f"{ruta}: falta la columna {error}")
            except (ValueError, TypeError, AttributeError):
                raise ValueError(f"{ruta}, línea {n}: datos incompletos o cantidad inválida")
            if codigo in productos:
                productos[codigo]["cantidad"] += cantidad
            else:
                productos[codigo] = {"nombre": (fila.get("nombre") or "").strip(), "cantidad": cantidad}
    return productos


def comparar(sistema, bodega):
    filas = []
    for codigo in sorted(sistema.keys() | bodega.keys()):
        s, b = sistema.get(codigo), bodega.get(codigo)
        en_sistema = s["cantidad"] if s else 0
        contado = b["cantidad"] if b else 0
        diferencia = contado - en_sistema
        if b is None:
            estado = "Solo en sistema"
        elif s is None:
            estado = "Solo en bodega"
        elif diferencia < 0:
            estado = "Falta"
        elif diferencia > 0:
            estado = "Sobra"
        else:
            estado = "OK"
        nombre = (s and s["nombre"]) or (b and b["nombre"]) or ""
        filas.append((codigo, nombre, en_sistema, contado, diferencia, estado))
    return filas


def guardar_excel(filas, ruta):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Cuadre"
    hoja.append(["Código", "Producto", "Sistema", "Bodega", "Diferencia", "Estado"])
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    for fila in filas:
        hoja.append(fila)
        n = hoja.max_row
        hoja.cell(n, 5).value = f"=D{n}-C{n}"
        color = COLORES.get(fila[5])
        if color:
            hoja.cell(n, 6).fill = PatternFill("solid", fgColor=color)
    for letra, ancho in zip("ABCDEF", (12, 28, 10, 10, 12, 17)):
        hoja.column_dimensions[letra].width = ancho
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = hoja.dimensions
    libro.save(ruta)


def main():
    p = argparse.ArgumentParser(description="Compara el stock del sistema con el conteo de bodega")
    p.add_argument("sistema")
    p.add_argument("bodega")
    p.add_argument("--salida", default="cuadre.xlsx")
    args = p.parse_args()
    try:
        filas = comparar(leer(args.sistema), leer(args.bodega))
    except (ValueError, OSError) as error:
        sys.exit(f"Error: {error}")
    guardar_excel(filas, args.salida)

    con_diferencia = [f for f in filas if f[5] != "OK"]
    print(f"{len(filas)} productos revisados, {len(con_diferencia)} con diferencias")
    for codigo, nombre, _, _, diferencia, estado in con_diferencia:
        print(f"  {codigo:<8} {nombre:<22} {diferencia:+4}  {estado}")
    print(f"Informe guardado en {args.salida}")


if __name__ == "__main__":
    main()
