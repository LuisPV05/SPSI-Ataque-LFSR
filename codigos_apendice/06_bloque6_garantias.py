"""Bloque 6 - Garantias teoricas de Berlekamp-Massey (comprobaciones con codigo)."""
import random
from itertools import product

def lfsr(c, inicio, n):
    """Primeros n bits del LFSR con coeficientes c=[c1..cL] y estado inicial."""
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]

def berlekamp_massey(s):
    """Devuelve (L, C, perfil, discrepancias).
    perfil[n] = complejidad lineal de los n+1 primeros bits; discrepancias[n] = d en el paso n."""
    C, B, L, m = [1], [1], 0, 1
    perfil, disc = [], []
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= C[i] * s[n - i] if i < len(C) else 0
        disc.append(d)
        if d == 1:
            T = C[:]
            Bm = [0] * m + B
            k = max(len(C), len(Bm))
            C = [x ^ y for x, y in zip(C + [0] * (k - len(C)), Bm + [0] * (k - len(Bm)))]
            if 2 * L <= n:
                L, B, m = n + 1 - L, T, 1
            else:
                m += 1
        else:
            m += 1
        perfil.append(L)
    return L, C, perfil, disc

def minimo_por_fuerza_bruta(s):
    """Menor L tal que algun LFSR de longitud L (con c_L = 0 o 1) genera s."""
    n = len(s)
    for L in range(n + 1):
        for c in product([0, 1], repeat=L):
            if all(s[j] == sum(c[i - 1] * s[j - i] for i in range(1, L + 1)) % 2
                   for j in range(L, n)):
                return L

if __name__ == "__main__":
    print("== 1. Ejemplo 7.4.1: 0...01 de n bits ==")
    print("n   :", list(range(1, 11)))
    print("L_n :", [berlekamp_massey([0] * (n - 1) + [1])[0] for n in range(1, 11)])

    print("\n== 2. Optimalidad (Teorema 7.4.2): B-M frente a fuerza bruta ==")
    for n in (6, 8):
        total = ok = 0
        for s in product([0, 1], repeat=n):
            total += 1
            ok += berlekamp_massey(list(s))[0] == minimo_por_fuerza_bruta(list(s))
        print(f"Sucesiones de {n} bits: {total}; L de B-M = L minimo en {ok}")

    print("\n== 3. Lema de Massey: si falla, L_(n+1) >= n+1-L_n ==")
    N, fallos, cumplen, exactos = 12, 0, 0, 0
    random.seed(1)
    for _ in range(20000):
        s = [random.randint(0, 1) for _ in range(N)]
        _, _, perfil, disc = berlekamp_massey(s)
        for n in range(1, N):
            if disc[n] == 1:
                fallos += 1
                cumplen += perfil[n] >= n + 1 - perfil[n - 1]
                exactos += perfil[n] == max(perfil[n - 1], n + 1 - perfil[n - 1])
    print("Fallos observados:", fallos)
    print("Cumplen la cota L_(n+1) >= n+1-L_n:", cumplen)
    print("Cumplen L_(n+1) = max(L_n, n+1-L_n):", exactos)

    print("\n== 4. Corolario 7.4.3: ultimo fallo antes del bit 2L ==")
    print(" L | pruebas | ultimo fallo (max) | cota 2L-1 | L final <= L")
    random.seed(2)
    for L in (4, 8, 12, 16):
        peor, ok = -1, True
        for _ in range(300):
            c = [random.randint(0, 1) for _ in range(L - 1)] + [1]
            e = [random.randint(0, 1) for _ in range(L)]
            if not any(e):
                e[0] = 1
            s = lfsr(c, e, 6 * L)
            Lf, _, perfil, disc = berlekamp_massey(s)
            ultimo = max((n for n, d in enumerate(disc) if d), default=-1)
            peor = max(peor, ultimo)
            ok &= Lf <= L
        print(f"{L:2d} |   300   |        {peor:3d}         |    {2*L-1:3d}    | {ok}")
