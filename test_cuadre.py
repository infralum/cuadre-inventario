import os
import tempfile
import unittest

from cuadre import comparar, leer


def producto(cantidad):
    return {"nombre": "x", "cantidad": cantidad}


class CuadreTest(unittest.TestCase):
    def escribir(self, texto):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write(texto)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_estados(self):
        sistema = {"A": producto(5), "B": producto(5), "C": producto(5), "D": producto(5)}
        bodega = {"A": producto(5), "B": producto(3), "C": producto(8), "E": producto(1)}
        estados = {f[0]: (f[4], f[5]) for f in comparar(sistema, bodega)}
        self.assertEqual(estados, {
            "A": (0, "OK"),
            "B": (-2, "Falta"),
            "C": (3, "Sobra"),
            "D": (-5, "Solo en sistema"),
            "E": (1, "Solo en bodega"),
        })

    def test_suma_codigos_repetidos(self):
        ruta = self.escribir("codigo,nombre,cantidad\na1,Caja,2\nA1 ,Caja,3\n")
        self.assertEqual(leer(ruta)["A1"]["cantidad"], 5)

    def test_cantidad_invalida_indica_la_linea(self):
        ruta = self.escribir("codigo,nombre,cantidad\nA1,Caja,2\nA2,Caja,dos\n")
        with self.assertRaisesRegex(ValueError, "línea 3"):
            leer(ruta)


if __name__ == "__main__":
    unittest.main()
