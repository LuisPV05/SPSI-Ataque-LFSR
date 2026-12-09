"""Bloque 8 - El ataque completo: LFSR de longitud 16, recuperacion con 2L bits
y experimento con menos de 2L bits conocidos."""

import random


def lfsr(c, inicio, n):
    """Primeros n bits del LFSR con coeficientes c=[c1..cL] y estado inicial [s0..s_{L-1}]."""
    s = list(inicio)
    while len(s) < n:
        s.append(sum(ci * s[-i] for i, ci in enumerate(c, 1)) % 2)
    return s[:n]


def berlekamp_massey(s):
    """Devuelve (L, C) con C = [1, c1, ..., cL] del LFSR mas corto que genera s."""
    C, B = [1], [1]
    L, m = 0, 1
    for n in range(len(s)):
        d = s[n]
        for i in range(1, L + 1):
            d ^= C[i] * s[n - i] if i < len(C) else 0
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
    return L, C + [0] * (L + 1 - len(C))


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
    L_rec, C_rec = berlekamp_massey(k_conocida)
    c_rec = C_rec[1:]
    k_rec = lfsr(c_rec, k_conocida[:L_rec], len(bits_cifrado))
    m_rec = xor_bits(bits_cifrado, k_rec)
    return L_rec, C_rec, m_rec


if __name__ == "__main__":
    # 1. Configuracion del LFSR de longitud 16: C(D) = 1 + D^2 + D^3 + D^5 + D^16
    L = 16
    c_real = [1 if i in (2, 3, 5, 16) else 0 for i in range(1, L + 1)]
    clave = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0]  # Estado inicial secreto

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