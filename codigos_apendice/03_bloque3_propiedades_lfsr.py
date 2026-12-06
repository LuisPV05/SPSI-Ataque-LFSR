"""Bloque 3 - Propiedades de un LFSR (comprobaciones con codigo)."""

def lfsr(c, inicio, n):
    """Primeros n bits del LFSR con coeficientes c=[c1..cL] y estado inicial [s0..s_{L-1}]."""
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]

def periodo(c, inicio):
    """Periodo de la sucesion: primera vez que el estado vuelve al inicial."""
    L, estado, p = len(c), tuple(inicio), 0
    s = lfsr(c, inicio, 2 ** L + L + 5)
    for p in range(1, 2 ** L + 2):
        if tuple(s[p:p + L]) == estado:
            return p

def rachas(s):
    """Rachas (tramos maximos de bits iguales) leyendo el periodo de forma circular."""
    n = len(s)
    # girar hasta que s[0] != s[-1] para no partir una racha por la mitad
    k = next((i for i in range(n) if s[i - 1] != s[i]), 0)
    t = s[k:] + s[:k]
    res, longitud = [], 1
    for i in range(1, n):
        if t[i] == t[i - 1]:
            longitud += 1
        else:
            res.append((t[i - 1], longitud)); longitud = 1
    res.append((t[-1], longitud))
    return res

def hamming(a, b):
    return sum(x != y for x, y in zip(a, b))

def mostrar(s): return "".join(map(str, s))

if __name__ == "__main__":
    print("== 1. Ejemplo guia: C(D) = 1 + D + D^4, estado inicial 1000 ==")
    c = [1, 0, 0, 1]
    s = lfsr(c, [1, 0, 0, 0], 15)
    print("Periodo (15 bits):", mostrar(s))
    print("Unos:", sum(s), " Ceros:", len(s) - sum(s))
    print("Periodo calculado:", periodo(c, [1, 0, 0, 0]))

    print("\n== 2. Periodo desde todos los estados iniciales no nulos ==")
    L = 4
    estados = [[(e >> i) & 1 for i in range(L - 1, -1, -1)] for e in range(1, 2 ** L)]
    print("Periodos obtenidos:", sorted({periodo(c, e) for e in estados}))

    print("\n== 3. Bloques de 4 bits en un periodo (m-sucesion) ==")
    ext = s + s[:3]
    bloques = [tuple(ext[i:i + 4]) for i in range(15)]
    print("Bloques distintos:", len(set(bloques)), "| aparece el bloque nulo:", (0, 0, 0, 0) in bloques)

    print("\n== 4. Rachas (lectura circular) ==")
    r = rachas(s)
    print("Numero total de rachas:", len(r))
    print("longitud | rachas de unos | rachas de ceros")
    for l in range(1, 5):
        u = sum(1 for b, ln in r if b == 1 and ln == l)
        z = sum(1 for b, ln in r if b == 0 and ln == l)
        print(f"   {l}     |       {u}        |       {z}")

    print("\n== 5. Distancia de Hamming con los 14 desplazamientos ==")
    print([hamming(s, s[k:] + s[:k]) for k in range(1, 15)])

    print("\n== 6. Comparacion de tres polinomios de grado 4 ==")
    casos = {
        "1+D^2+D^4 (reducible)": [0, 1, 0, 1],
        "1+D+D^2+D^3+D^4 (irreducible, no primitivo)": [1, 1, 1, 1],
        "1+D+D^4 (primitivo)": [1, 0, 0, 1],
    }
    for nombre, cc in casos.items():
        ps = sorted({periodo(cc, e) for e in estados})
        print(f"{nombre}: periodos {ps}")
    print("Desde 1000 con 1+D^2+D^4:", mostrar(lfsr([0, 1, 0, 1], [1, 0, 0, 0], 12)))
    print("Desde 1101 con 1+D^2+D^4:", mostrar(lfsr([0, 1, 0, 1], [1, 1, 0, 1], 12)))
