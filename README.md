# SPSI-Ataque-LFSR

Desarrollo de cada bloque: qué buscar, qué hacer y qué entregar
Todas las referencias son a los apuntes que me pasaste (capítulo 7, sección 7.1 a 7.4 y 7.9). Casi toda la información ya está ahí, así que el trabajo es entenderla, reformularla con vuestras palabras y demostrarla con código.

El projecto seguira la siguiente estructura: 
![Estructura](https://github.com/LuisPV05/SPSI-Ataque-LFSR/blob/main/EstructuraSPSI.png)


## Bloque 1. Introducción y motivación (A)
Qué hay que contar
- Qué es un cifrado en flujo: se combina el mensaje con una secuencia cifrante mediante XOR, c = m ⊕ k y m = c ⊕ k.
- Por qué descifrar es lo mismo que cifrar: (m ⊕ k) ⊕ k = m.
- La libreta de un solo uso como caso ideal (clave aleatoria, tan larga como el mensaje, un solo uso) y por qué es poco práctica.
- La idea de reemplazar esa clave enorme por una secuencia generada por un algoritmo a partir de una clave corta.
- Enunciar el objetivo: mostrar que un LFSR solo no sirve para cifrar.
Dónde buscar: sección 7.1 de los apuntes (Ejemplo 7.1.1 con SI/NO, Teorema 7.1.1 de secreto perfecto).
Qué hacer: preparad un mini-ejemplo de XOR con 8 bits para enseñar en pantalla. No hace falta demostrar el teorema de secreto perfecto, basta con mencionarlo.
Entregable: 1/2 página en la memoria y 1 diapositiva con la fórmula y el objetivo.


## Bloque 2. Qué es un LFSR (B)
Qué hay que contar
- Un LFSR es una fila de L celdas de un bit; en cada paso sale un bit, se desplazan las demás y entra uno nuevo calculado con XOR de algunas celdas.
- Definición formal: polinomio de conexión C(D) = 1 + c₁D + … + c_L D^L y estado inicial. La regla es s_j = c₁s_{j-1} ⊕ … ⊕ c_L s_{j-L}.
- Ejemplo guía: C(D) = 1 + D + D⁴, regla s_j = s_{j-1} ⊕ s_{j-4}, estado inicial 1000, sucesión 100011110101100… de periodo 15.
- Por qué es interesante para la criptografía: hardware muy barato y rapidísimo.
Dónde buscar: sección 7.3, Definición 7.3.1 y Ejemplo 7.3.1 (tabla de estados).
Qué hacer: dibujad un esquema del registro con las celdas y las conexiones (en papel o con una herramienta de dibujo). Eso da mucho valor al vídeo. Implementad la función lfsr(c, inicio, n) y comprobad que reproduce la sucesión del ejemplo.
Entregable: 1 página con el esquema, la definición y la tabla de estados del ejemplo.


## Bloque 3. Propiedades del LFSR (C)
Qué hay que contar
- El periodo es como mucho 2^L − 1 porque el estado nulo no se puede alcanzar (Lema 7.3.1).
- Polinomio primitivo = periodo máximo desde cualquier estado no nulo. Dar contraejemplos: 1 + D² + D⁴ = (1+D+D²)² tiene periodos 3 y 6.
- m-sucesión y postulados de Golomb: equilibrio de unos y ceros, distribución de rachas, autocorrelación constante.
- Comprobar con el ejemplo: el periodo 100011110101100 tiene 8 unos y 7 ceros.
Dónde buscar: sección 7.2 (postulados de Golomb) y 7.3 (Teoremas 7.3.2 y 7.3.3, Ejemplo 7.3.2 con la tabla de rachas).
Qué hacer: no demostréis los teoremas, comprobadlos con código (contar unos, rachas y calcular el periodo). Eso es más claro en vídeo que una demostración. El mensaje que hay que transmitir: estadísticamente parece aleatorio, pero eso no basta.
Entregable: 1,5 páginas con los resultados y una tabla o gráfica de rachas.


## Bloque 4. La debilidad: linealidad y complejidad lineal (A)
Qué hay que contar
- Qué es la complejidad lineal L(s): la longitud del LFSR más corto que genera una sucesión.
- Dos ejemplos de contraste: una sucesión regular (110110110…) tiene complejidad 2, y una aleatoria tiene complejidad cercana a la mitad de su longitud.
- El perfil de complejidad lineal (Figura 7.1).
- La idea clave: un LFSR de longitud L queda determinado por 2L bits consecutivos, así que un atacante que conozca 2L bits de secuencia cifrante lo reconstruye entero.
Dónde buscar: sección 7.4 (Definición 7.4.1, Ejemplos 7.4.1, 7.4.3 y 7.4.4) y el párrafo final de la sección 7.4 con la consecuencia criptográfica.
Qué hacer: generad bits aleatorios, calculad su perfil de complejidad lineal y haced la gráfica (la "escalera" cerca de la recta n/2). Esto lo puede hacer A en Python, y es el material gráfico más vistoso del trabajo.
Entregable: 1,5 páginas con la gráfica y la explicación.


## Bloque 5. El algoritmo de Berlekamp-Massey (B)
Qué hay que contar
- El algoritmo recorre la sucesión bit a bit y mantiene un LFSR ⟨C, L⟩ que genera lo leído hasta ahora.
- En cada paso calcula la discrepancia d = s_n ⊕ c₁s_{n-1} ⊕ … ⊕ c_L s_{n-L}: 0 si acierta, 1 si falla.
- Si d = 0, no se cambia nada. Si d = 1, se corrige C ← C + DᵐB, y si 2L ≤ n la longitud pasa a n+1−L.
- La intuición: se suma un polinomio que falló en el mismo bit, de modo que los dos errores se cancelan y los aciertos anteriores se conservan.
Dónde buscar: sección 7.4, apartado "El algoritmo de Berlekamp-Massey" y la función berlekamp_massey de la sección 7.9. La referencia de García Miranda [35] también ayuda.
Qué hacer: escribid el algoritmo en pseudocódigo con vuestras palabras y luego en Python. Es el bloque más difícil, así que B debe estar muy seguro. Entended bien qué son B y m (el polinomio guardado y los pasos desde el último cambio).
Entregable: 2 páginas con pseudocódigo, explicación de las variables y la idea de la corrección.


## Bloque 6. Garantías teóricas (C)
Qué hay que contar
- Lema de Massey: si un LFSR falla, cualquier LFSR que genere lo anterior más ese bit necesita longitud al menos n+1−L.
- Teorema 7.4.2: tras procesar n bits, el algoritmo da exactamente la complejidad lineal L_n (es óptimo).
- Corolario 7.4.3: si la sucesión la genera un LFSR de longitud L, tras leer 2L bits el algoritmo ya no cambia. Esto justifica el número 2L.
Dónde buscar: Lema 7.4.1, Teorema 7.4.2 y Corolario 7.4.3. El Corolario es lo único que realmente tenéis que dominar.
Qué hacer: no copiéis las demostraciones. Explicad con palabras el argumento del Corolario: el LFSR real tiene longitud L, así que L_n ≤ L siempre; si fallara a partir del bit 2L, la longitud saltaría a más de L, lo cual es imposible.
Entregable: 1 página.


## Bloque 7. Ejemplo a mano (A)
Qué hay que contar
- Aplicar el algoritmo a 100110100100 y rellenar la tabla (n, s_n, d, C(D), L).
- Resultado: C(D) = 1 + D² + D⁵ con L = 5, hallado tras 10 = 2·5 bits.
- Comentar los pasos interesantes: primer 1 (L salta a 1), paso 3 (L pasa a 3) y el paso 7 con la corrección explicada (sección "Una corrección, en color").
- Comprobar que los bits siguientes ya no cambian el LFSR.
Dónde buscar: Ejemplo 7.4.2 y su tabla en la sección 7.4.
Qué hacer: replicad la tabla con vuestro propio código usando el parámetro traza de berlekamp_massey. Comparad vuestra salida con la del apunte: si coinciden, la implementación es correcta. Podéis hacer también el Ejercicio 7.4.1 (10111100010011, resultado 1+D³+D⁴) como segundo ejemplo.
Entregable: 1 página con la tabla.

 
## Bloque 8. El ataque completo (B)
Es el corazón del trabajo.
Pasos de la demo
1. Elegir un LFSR de longitud 16 con polinomio primitivo y un estado inicial secreto (la clave).
2. Cifrar un texto: convertir a bits (ASCII, 8 bits por carácter) y hacer XOR con la secuencia.
3. Suponer que el atacante conoce los primeros caracteres del texto llano. Con L = 16 necesita 32 bits, es decir, 4 caracteres (por ejemplo, "From" o "Hola").
4. XOR de esos bits conocidos con el cifrado: obtiene 32 bits de secuencia cifrante.
5. Aplicar Berlekamp-Massey: sale L = 16 y el polinomio.
6. Regenerar toda la secuencia con ese LFSR, hacer XOR con el cifrado y leer el mensaje.
Dónde buscar: Ejercicio 7.9.1 (apartado 2) y la consecuencia criptográfica al final de la sección 7.4. Para el polinomio primitivo de grado 16, buscad una tabla de polinomios primitivos (por ejemplo x¹⁶+x⁵+x³+x²+1) y comprobad que es primitivo con vuestro código (periodo 65535).
Qué hacer también
- Probar con menos de 2L bits (por ejemplo 20) y mostrar que falla: el LFSR recuperado es incorrecto. Esto aporta un resultado más interesante.
- Medir cuántos bits mínimos hacen falta en la práctica.
Entregable: 2 páginas con código resumido, capturas de salida y tabla con "bits conocidos → ¿éxito?".


## Bloque 9. Conclusiones y defensas (C)
Qué hay que contar
- Un LFSR solo es completamente inseguro, aunque supere los postulados de Golomb y tenga periodo máximo.
- Alargar L no soluciona nada: con L = 128 bastan 256 bits conocidos.
- Cómo se evita: generadores no lineales (combinados como Geffe, filtrados, con control de reloj como A5/1) y cifrados modernos como ChaCha20.
- Matiz importante: la complejidad lineal alta es necesaria pero no suficiente (el ejemplo de Geffe con complejidad 181 se rompe igualmente por correlación).
- Referencia al ataque con texto llano conocido: en la práctica, las cabeceras fijas de ficheros o protocolos dan esos bits.
Dónde buscar: sección 7.5 (Geffe), 7.6 (A5/1), Ejemplo 7.4.5 y la conclusión de la sección 7.4.

## Entregable: 1 página con las conclusiones y una breve reflexión personal.
Cómo organizar el trabajo de búsqueda (consejos prácticos)
1. Leed todos la sección 7.1 a 7.4 entera antes de repartiros nada; son unas 14 páginas y os dará el hilo común.
2. Cada uno resume en 5-6 líneas lo que va a explicar y lo comparte, para detectar solapamientos.
3. Fuentes a citar: los apuntes de García Olmedo (cap. 7), García Miranda [34, 35] y el libro de Menezes et al. (Handbook of Applied Cryptography, cap. 6, que trata los LFSR y Berlekamp-Massey) y, si queréis una fuente original, Massey (1969), Shift-register synthesis and BCH decoding.
4. Un solo repositorio o carpeta compartida con el código común, para que todos usen las mismas funciones y no haya discrepancias entre los resultados de la memoria y los del vídeo.
5. Dejad para el final la introducción y las conclusiones de la memoria: se escriben mejor cuando ya todo está hecho.
Reparto final de tareas extras para equilibrar
Persona Bloques Extra A 1, 4, 7 Gráfica del perfil de complejidad lineal + portada e índice B 2, 5, 8 Código principal (lfsr, berlekamp_massey, ataque) C 3, 6, 9 Diapositivas + bibliografía + revisión final de formato

