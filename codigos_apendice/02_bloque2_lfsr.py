"""Bloque 2 - Que es un LFSR: implementacion y comprobacion del Ejemplo 7.3.1."""


def lfsr(c, inicio, n):
    """Primeros n bits del LFSR con coeficientes c=[c1..cL] y estado inicial [s0..s_{L-1}]."""
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]


def mostrar(bits):
    return "".join(map(str, bits))


if __name__ == "__main__":
    # Ejemplo 7.3.1: C(D) = 1 + D + D^4 -> c = [1, 0, 0, 1], estado inicial 1000
    c = [1, 0, 0, 1]
    inicio = [1, 0, 0, 0]
    L = len(c)

    print("== Ejemplo 7.3.1: C(D) = 1 + D + D^4, estado inicial 1000 ==")
    s = lfsr(c, inicio, 30)
    print("Primeros 30 bits:", mostrar(s))
    print("Un periodo (15 bits):", mostrar(s[:15]))

    print("\nTabla de estados (pasos 0 a 15):")
    for j in range(16):
        estado = mostrar(s[j:j + L])
        print(f"Paso {j:2d}: {estado}  (sale s_{j} = {s[j]})")