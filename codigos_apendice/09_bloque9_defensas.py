"""Bloque 9 - Generador de Geffe: complejidad lineal y ataque por correlacion."""
import random

def lfsr(c, inicio, n):
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]

def coef(grados, L):
    """Coeficientes [c1..cL] a partir de los exponentes del polinomio de conexion."""
    return [1 if i in grados else 0 for i in range(1, L + 1)]

def berlekamp_massey(s):
    C, B, L, m = [1], [1], 0, 1
    perfil = []
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= C[i] * s[n - i] if i < len(C) else 0
        if d:
            T = C[:]; Bm = [0] * m + B; k = max(len(C), len(Bm))
            C = [x ^ y for x, y in zip(C + [0] * (k - len(C)), Bm + [0] * (k - len(Bm)))]
            if 2 * L <= n: L, B, m = n + 1 - L, T, 1
            else: m += 1
        else: m += 1
        perfil.append(L)
    return L, perfil

def geffe(x1, x2, x3):
    return [b if a else c for a, b, c in zip(x1, x2, x3)]   # z = x2 si x1=1, x3 si x1=0

# Los tres LFSR del Ejemplo 7.5.1: 1+D+D^7, 1+D^2+D^11, 1+D+D^2+D^5+D^13
LONG = (7, 11, 13)
C1, C2, C3 = coef({1, 7}, 7), coef({2, 11}, 11), coef({1, 2, 5, 13}, 13)

def estados(L):
    return [[(e >> i) & 1 for i in range(L)] for e in range(1, 2 ** L)]

def coincidencia(a, b): return sum(x == y for x, y in zip(a, b)) / len(a)

if __name__ == "__main__":
    random.seed(7)
    sec = [[random.randint(0, 1) for _ in range(L)] for L in LONG]
    for e in sec:
        if not any(e): e[0] = 1
    N = 400
    x = [lfsr(C1, sec[0], N), lfsr(C2, sec[1], N), lfsr(C3, sec[2], N)]
    z = geffe(*x)

    print("== 1. Coincidencia de la salida z con cada LFSR (400 bits) ==")
    for i in range(3):
        print(f"z con x{i+1}: {coincidencia(z, x[i]):.3f}")

    print("\n== 2. Complejidad lineal de la salida de Geffe ==")
    _, perfil = berlekamp_massey(z)
    for n in (32, 361):
        print(f"L_n con n = {n:4d} bits: {perfil[n-1]}")

    print("\n== 3. Ataque por correlacion (400 bits de secuencia cifrante) ==")
    for nombre, C, L, real in (("x2", C2, 11, sec[1]), ("x3", C3, 13, sec[2])):
        res = sorted(((coincidencia(z, lfsr(C, e, N)), e) for e in estados(L)), reverse=True)
        media = sum(r[0] for r in res[1:]) / (len(res) - 1)
        print(f"{nombre}: {len(res)} estados | mejor {res[0][0]:.3f} | segundo {res[1][0]:.3f}"
              f" | media {media:.3f} | acierta: {res[0][1] == real}")
    print("Pruebas con correlacion: 127 + 2047 + 8191 =", 127 + 2047 + 8191)
    print("Busqueda exhaustiva    : 127 * 2047 * 8191 =", 127 * 2047 * 8191)
