#!/usr/bin/env python3
"""
Anexo de codigos ejecutables - Memoria del Proyecto de Criptografia (SPSI, UGR)
Titulo: Ataque a un LFSR con el algoritmo de Berlekamp-Massey
Autores: Pablo Ordonez Gomez, Luis Perez Velasco y Angel Moreno Exposito

Este archivo reune y ejecuta en orden todos los experimentos en Python
recogidos en el apendice de la memoria:
  - Apartado 2: Que es un LFSR
  - Apartado 3: Propiedades de un LFSR (periodo, primitivos y Golomb)
  - Apartado 6: Garantias teoricas de Berlekamp-Massey
  - Apartado 8: El ataque completo (LFSR de 16 bits y umbral de 2L bits)
  - Apartado 9: Conclusiones y defensas (generador de Geffe y correlacion)

Uso:
  python anexo_codigos_completo.py            # Ejecuta todos los apartados
  python anexo_codigos_completo.py 2 8 9      # Ejecuta solo los indicados
"""

import random
import sys
from itertools import product


# ==============================================================================
# FUNCIONES COMUNES (LFSR y algoritmo de Berlekamp-Massey)
# ==============================================================================

def lfsr(c, inicio, n):
    """Primeros n bits del LFSR con coeficientes c=[c1..cL] y estado inicial [s0..s_{L-1}]."""
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]


def berlekamp_massey(s):
    """Algoritmo de Berlekamp-Massey sobre la sucesion binaria s.
    Devuelve (L, C, perfil, discrepancias) donde:
      - L: complejidad lineal de s
      - C: polinomio de conexion [1, c1, ..., cL] de longitud L+1
      - perfil[n]: complejidad lineal de los n+1 primeros bits
      - discrepancias[n]: discrepancia d en el paso n
    """
    C, B = [1], [1]
    L, m = 0, 1
    perfil, disc = [], []
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= C[i] * s[n - i] if i < len(C) else 0
        disc.append(d)
        if d == 0:
            m += 1
        else:
            T = C[:]
            Bm = [0] * m + B
            n_max = max(len(C), len(Bm))
            C = C + [0] * (n_max - len(C))
            Bm = Bm + [0] * (n_max - len(Bm))
            C = [x ^ y for x, y in zip(C, Bm)]
            if 2 * L <= n:
                L, B, m = n + 1 - L, T, 1
            else:
                m += 1
            while len(C) > L + 1 and C[-1] == 0:
                C.pop()
        perfil.append(L)
    return L, C + [0] * (L + 1 - len(C)), perfil, disc


def mostrar(bits):
    """Formatea una lista de bits como cadena binaria."""
    return "".join(map(str, bits))


def cabecera(titulo):
    """Imprime un separador visual para cada apartado."""
    linea = "=" * 78
    print(f"\n{linea}\n{titulo}\n{linea}")


# ==============================================================================
# APARTADO 2: QUE ES UN LFSR
# ==============================================================================

def ejecutar_apartado_2():
    cabecera("APARTADO 2: Que es un LFSR")

    # Ejemplo guia: C(D) = 1 + D + D^4 -> c = [1, 0, 0, 1], estado inicial 1000
    c = [1, 0, 0, 1]
    inicio = [1, 0, 0, 0]
    L = len(c)

    print("== Ejemplo guia: C(D) = 1 + D + D^4, estado inicial 1000 ==")
    s = lfsr(c, inicio, 30)
    print("Primeros 30 bits:", mostrar(s))
    print("Un periodo (15 bits):", mostrar(s[:15]))

    print("\nTabla de estados (pasos 0 a 15):")
    for j in range(16):
        estado = mostrar(s[j:j + L])
        print(f"Paso {j:2d}: {estado}  (sale s_{j} = {s[j]})")


# ==============================================================================
# APARTADO 3: PROPIEDADES DE UN LFSR
# ==============================================================================

def periodo(c, inicio):
    """Periodo de la sucesion: primera vez que el estado vuelve al inicial."""
    L, estado = len(c), tuple(inicio)
    s = lfsr(c, inicio, 2 ** L + L + 5)
    for p in range(1, 2 ** L + 2):
        if tuple(s[p:p + L]) == estado:
            return p
    return -1


def rachas(s):
    """Rachas (tramos maximos de bits iguales) leyendo el periodo de forma circular."""
    n = len(s)
    # Girar hasta que s[0] != s[-1] para no partir una racha por la mitad
    k = next((i for i in range(n) if s[i - 1] != s[i]), 0)
    t = s[k:] + s[:k]
    res, longitud = [], 1
    for i in range(1, n):
        if t[i] == t[i - 1]:
            longitud += 1
        else:
            res.append((t[i - 1], longitud))
            longitud = 1
    res.append((t[-1], longitud))
    return res


def hamming(a, b):
    """Distancia de Hamming entre dos secuencias binarias de igual longitud."""
    return sum(x != y for x, y in zip(a, b))


def ejecutar_apartado_3():
    cabecera("APARTADO 3: Propiedades de un LFSR (periodo, primitivos y Golomb)")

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


# ==============================================================================
# APARTADO 6: GARANTIAS TEORICAS DE BERLEKAMP-MASSEY
# ==============================================================================

def minimo_por_fuerza_bruta(s):
    """Menor L tal que algun LFSR de longitud L (con c_L = 0 o 1) genera s."""
    n = len(s)
    for L in range(n + 1):
        for c in product([0, 1], repeat=L):
            if all(s[j] == sum(c[i - 1] * s[j - i] for i in range(1, L + 1)) % 2
                   for j in range(L, n)):
                return L
    return n


def ejecutar_apartado_6():
    cabecera("APARTADO 6: Garantias teoricas de Berlekamp-Massey")

    print("== 1. Caso extremo: 0...01 de n bits ==")
    print("n   :", list(range(1, 11)))
    print("L_n :", [berlekamp_massey([0] * (n - 1) + [1])[0] for n in range(1, 11)])

    print("\n== 2. Optimalidad: B-M frente a fuerza bruta ==")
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

    print("\n== 4. Corolario de los 2L bits: ultimo fallo antes del bit 2L ==")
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
            Lf, _, _, disc = berlekamp_massey(s)
            ultimo = max((n for n, d in enumerate(disc) if d), default=-1)
            peor = max(peor, ultimo)
            ok &= Lf <= L
        print(f"{L:2d} |   300   |        {peor:3d}         |    {2*L-1:3d}    | {ok}")


# ==============================================================================
# APARTADO 8: EL ATAQUE COMPLETO
# ==============================================================================

def periodo_rapido(c, inicio):
    """Calcula el periodo del LFSR avanzando el registro paso a paso."""
    L = len(c)
    tomas = [i for i, ci in enumerate(c, 1) if ci == 1]
    estado = list(inicio)
    objetivo = list(inicio)
    for p in range(1, 2 ** L + 1):
        nuevo = 0
        for i in tomas:
            nuevo ^= estado[-i]
        estado = estado[1:] + [nuevo]
        if estado == objetivo:
            return p
    return -1


def texto_a_bits(texto):
    """Codifica un texto ASCII en lista de bits (8 bits por caracter, MSB primero)."""
    bits = []
    for byte in texto.encode("ascii"):
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def bits_a_texto(bits):
    """Decodifica una lista de bits (multiplo de 8) a texto ASCII imprimible."""
    chars = []
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for b in bits[i:i + 8]:
            val = (val << 1) | b
        chars.append(chr(val) if 32 <= val <= 126 else ".")
    return "".join(chars)


def bits_a_hex(bits):
    """Convierte una lista de bits (multiplo de 8) a cadena hexadecimal."""
    res = []
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for b in bits[i:i + 8]:
            val = (val << 1) | b
        res.append(f"{val:02X}")
    return "".join(res)


def xor_bits(a, b):
    return [x ^ y for x, y in zip(a, b)]


def formatear_polinomio(C):
    """Representa C = [1, c1, ..., cL] en formato legible."""
    terminos = ["1"] + [f"D^{i}" if i > 1 else "D" for i in range(1, len(C)) if C[i] == 1]
    return " + ".join(terminos)


def atacar(bits_cifrado, bits_llano_conocido):
    """Ejecuta el ataque de texto llano conocido usando Berlekamp-Massey."""
    k_conocida = xor_bits(bits_cifrado[:len(bits_llano_conocido)], bits_llano_conocido)
    L_rec, C_rec, _, _ = berlekamp_massey(k_conocida)
    c_rec = C_rec[1:]
    k_rec = lfsr(c_rec, k_conocida[:L_rec], len(bits_cifrado))
    m_rec = xor_bits(bits_cifrado, k_rec)
    return L_rec, C_rec, m_rec


def ejecutar_apartado_8():
    cabecera("APARTADO 8: El ataque completo (LFSR de 16 bits)")

    # 1. Configuracion del LFSR de longitud 16: C(D) = 1 + D^2 + D^3 + D^5 + D^16
    L = 16
    c_real = [1 if i in (2, 3, 5, 16) else 0 for i in range(1, L + 1)]
    clave = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0]

    print("== 1. Verificacion de polinomio primitivo (L = 16) ==")
    p = periodo_rapido(c_real, clave)
    print(f"Polinomio real: C(D) = {formatear_polinomio([1] + c_real)}")
    print(f"Periodo obtenido: {p} (esperado 2^16 - 1 = {2**L - 1}) -> Primitivo: {p == 2**L - 1}")

    # 2. Cifrado del mensaje en ASCII
    mensaje = "Hola, nos vemos manana a las 10 en el punto acordado."
    m_bits = texto_a_bits(mensaje)
    k_real = lfsr(c_real, clave, len(m_bits))
    c_bits = xor_bits(m_bits, k_real)

    print("\n== 2. Cifrado del mensaje ==")
    print(f"Mensaje ({len(mensaje)} chars, {len(m_bits)} bits): {mensaje}")
    print(f"Cifrado (hex, primeros 16 bytes): {bits_a_hex(c_bits[:128])}...")

    # 3. Ataque completo con 2L = 32 bits (4 caracteres: "Hola")
    prefijo = "Hola"
    L_rec, C_rec, m_rec = atacar(c_bits, texto_a_bits(prefijo))
    texto_rec = bits_a_texto(m_rec)

    print("\n== 3. Ataque con 2L = 32 bits conocidos ('Hola') ==")
    print(f"L recuperada: {L_rec}")
    print(f"C(D) recuperado: {formatear_polinomio(C_rec)}")
    print(f"Coincide con C(D) real: {C_rec == [1] + c_real}")
    print(f"Mensaje recuperado: {texto_rec}")
    print(f"Descifrado exacto: {texto_rec == mensaje}")

    # 4. Experimento con menos de 2L bits conocidos
    print("\n== 4. Ataque variando el numero de bits conocidos ==")
    print("Bits | Chars | L_rec | Polinomio exacto | Exito | Inicio recuperado")
    for nb in (16, 20, 24, 28, 30, 31, 32):
        L_r, C_r, m_r = atacar(c_bits, m_bits[:nb])
        txt_r = bits_a_texto(m_r)
        pol_ok = (C_r == [1] + c_real)
        exito = (txt_r == mensaje)
        print(f"{nb:4d} | {nb/8:5.2f} | {L_r:5d} | {str(pol_ok):16s} | {str(exito):5s} | {txt_r[:26]}")

    # 5. Minimo practico de bits necesarios para este mensaje y sobre 500 claves aleatorias
    print("\n== 5. Minimo de bits necesarios en la practica ==")
    min_caso = next(nb for nb in range(1, 33) if atacar(c_bits, m_bits[:nb])[1] == [1] + c_real)
    print(f"Minimo en este ejemplo concreto: {min_caso} bits")

    random.seed(2026)
    minimos = []
    for _ in range(500):
        est = [random.randint(0, 1) for _ in range(L)]
        if not any(est):
            est[0] = 1
        seq = lfsr(c_real, est, 2 * L)
        for nb in range(L, 2 * L + 1):
            if berlekamp_massey(seq[:nb])[1] == [1] + c_real:
                minimos.append(nb)
                break
    conteo = {k: minimos.count(k) for k in sorted(set(minimos))}
    print(f"Sobre 500 claves aleatorias (L = 16): min = {min(minimos)}, max = {max(minimos)}, media = {sum(minimos)/len(minimos):.2f}")
    print("Distribucion (bits necesarios: numero de claves):", conteo)


# ==============================================================================
# APARTADO 9: CONCLUSIONES Y DEFENSAS (GENERADOR DE GEFFE)
# ==============================================================================

def coef(grados, L):
    """Coeficientes [c1..cL] a partir de los exponentes del polinomio de conexion."""
    return [1 if i in grados else 0 for i in range(1, L + 1)]


def geffe(x1, x2, x3):
    """Salida del generador de Geffe: z = x2 si x1 = 1, x3 si x1 = 0."""
    return [b if a else c for a, b, c in zip(x1, x2, x3)]


def estados_no_nulos(L):
    return [[(e >> i) & 1 for i in range(L)] for e in range(1, 2 ** L)]


def coincidencia(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)


def ejecutar_apartado_9():
    cabecera("APARTADO 9: Conclusiones y defensas (Generador de Geffe)")

    # Tres LFSR de longitudes 7, 11 y 13: 1+D+D^7, 1+D^2+D^11, 1+D+D^2+D^5+D^13
    LONG = (7, 11, 13)
    C1, C2, C3 = coef({1, 7}, 7), coef({2, 11}, 11), coef({1, 2, 5, 13}, 13)

    random.seed(7)
    sec = [[random.randint(0, 1) for _ in range(L)] for L in LONG]
    for e in sec:
        if not any(e):
            e[0] = 1

    N = 400
    x = [lfsr(C1, sec[0], N), lfsr(C2, sec[1], N), lfsr(C3, sec[2], N)]
    z = geffe(*x)

    print("== 1. Coincidencia de la salida z con cada LFSR (400 bits) ==")
    for i in range(3):
        print(f"z con x{i+1}: {coincidencia(z, x[i]):.3f}")

    print("\n== 2. Complejidad lineal de la salida de Geffe ==")
    _, _, perfil, _ = berlekamp_massey(z)
    for n in (32, 361):
        print(f"L_n con n = {n:4d} bits: {perfil[n-1]}")

    print("\n== 3. Ataque por correlacion (400 bits de secuencia cifrante) ==")
    for nombre, C, L, real in (("x2", C2, 11, sec[1]), ("x3", C3, 13, sec[2])):
        res = sorted(((coincidencia(z, lfsr(C, e, N)), e) for e in estados_no_nulos(L)), reverse=True)
        media = sum(r[0] for r in res[1:]) / (len(res) - 1)
        print(f"{nombre}: {len(res)} estados | mejor {res[0][0]:.3f} | segundo {res[1][0]:.3f}"
              f" | media {media:.3f} | acierta: {res[0][1] == real}")
    print("Pruebas con correlacion: 127 + 2047 + 8191 =", 127 + 2047 + 8191)
    print("Busqueda exhaustiva    : 127 * 2047 * 8191 =", 127 * 2047 * 8191)


# ==============================================================================
# PUNTO DE ENTRADA PRINCIPAL
# ==============================================================================

APARTADOS = {
    "2": ejecutar_apartado_2,
    "3": ejecutar_apartado_3,
    "6": ejecutar_apartado_6,
    "8": ejecutar_apartado_8,
    "9": ejecutar_apartado_9,
}

if __name__ == "__main__":
    seleccion = sys.argv[1:] if len(sys.argv) > 1 else list(APARTADOS.keys())
    for num in seleccion:
        if num in APARTADOS:
            APARTADOS[num]()
        else:
            print(f"Apartado '{num}' no encontrado. Disponibles: {', '.join(APARTADOS.keys())}")
