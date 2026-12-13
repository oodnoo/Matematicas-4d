"""
Esponja de Menger en Python.

- Dentro de Blender (Scripting > Run Script): crea el objeto en la escena.
- Fuera de Blender:  python menger_sponge.py [nivel] [salida.obj]
  Exporta un .obj sin dependencias externas.

Solo genera las caras visibles (sin caras internas entre cubos),
y los vértices son compartidos, así que la malla sale limpia.
"""
import sys

NIVEL = 3        # 0..4 (el 4 ya son 160.000 cubos)
TAMANO = 2.0     # lado total de la esponja

# Caras de un cubo unitario: (dirección del vecino, 4 esquinas en orden CCW visto desde fuera)
CARAS = [
    ((1, 0, 0),  [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
    ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
    ((0, 1, 0),  [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]),
    ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
    ((0, 0, 1),  [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
    ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]),
]


def lleno(x, y, z, n):
    """Una celda está vacía si en algún nivel 2+ de sus dígitos en base 3 valen 1."""
    lado = 3 ** n
    if not (0 <= x < lado and 0 <= y < lado and 0 <= z < lado):
        return False
    for _ in range(n):
        if (x % 3 == 1) + (y % 3 == 1) + (z % 3 == 1) >= 2:
            return False
        x //= 3; y //= 3; z //= 3
    return True


def menger(n=NIVEL, tamano=TAMANO):
    lado = 3 ** n
    escala = tamano / lado
    mitad = tamano / 2
    verts, caras, indice = [], [], {}

    def v(p):
        if p not in indice:
            indice[p] = len(verts)
            verts.append(tuple(c * escala - mitad for c in p))
        return indice[p]

    for x in range(lado):
        for y in range(lado):
            for z in range(lado):
                if not lleno(x, y, z, n):
                    continue
                for (dx, dy, dz), esquinas in CARAS:
                    if not lleno(x + dx, y + dy, z + dz, n):
                        caras.append([v((x + a, y + b, z + c)) for a, b, c in esquinas])
    return verts, caras


def a_obj(verts, caras, ruta):
    with open(ruta, "w") as f:
        f.write("# Esponja de Menger\no MengerSponge\n")
        for x, y, z in verts:
            f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
        for cara in caras:
            f.write("f " + " ".join(str(i + 1) for i in cara) + "\n")


def a_blender(verts, caras, nombre="MengerSponge"):
    import bpy
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(verts, [], caras)
    malla.update()
    obj = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    return obj


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        en_blender = True
    except ImportError:
        en_blender = False

    if en_blender:
        verts, caras = menger(NIVEL, TAMANO)
        a_blender(verts, caras)
        print(f"Menger nivel {NIVEL}: {len(verts)} vértices, {len(caras)} caras")
    else:
        nivel = int(sys.argv[1]) if len(sys.argv) > 1 else NIVEL
        salida = sys.argv[2] if len(sys.argv) > 2 else f"menger_nivel{nivel}.obj"
        verts, caras = menger(nivel, TAMANO)
        a_obj(verts, caras, salida)
        print(f"Menger nivel {nivel}: {len(verts)} vértices, {len(caras)} caras -> {salida}")
