# Fórmula de Tipster diario

**Objetivo:** dar una probabilidad calculada siempre igual y la cuota mínima a partir de la cual una apuesta compensa.

1. **Sin comisión:** `p_i = (1/cuota_i) / suma(1/cuota)`, y media entre casas.
2. **Ganador y goles (más o menos de 2,5):** `logit(p) = a * logit(mercado) + b`, con `a` y `b` ajustados con el histórico (`parametros.json`).
3. **Córners, tiros a puerta y tarjetas amarillas:** media esperada de cada equipo
   `log(mu) = c1*log(media liga) + c2*log(a favor) + c3*log(en contra del rival) + c4*log(p_local/p_visitante) + c5`.
   Las medias de cada equipo se acercan a las de su liga cuando hay pocos partidos. La probabilidad sale de una binomial negativa.
   Resultado final en escala logit: 65 % mercado y 35 % modelo.
4. **Jugadores (tiros a puerta):** media por 90 minutos, corregida por minutos previstos y rival. Misma mezcla. Sin comprobar con histórico.
5. **Más mercados de gol** (más de 1,5 o 3,5, marcan los dos, goles de un equipo, doble oportunidad, empate devuelve, ganador y más de 1,5): del ganador y del más de 2,5, ya corregidos, se deducen las medias de gol de cada equipo (Poisson con la corrección de Dixon y Coles, rho = -0,06). Si hay cuotas directas de ese mercado, cuentan la mitad.
6. **Combinadas:** producto de las probabilidades, solo con partidos distintos.
7. **Cuota mínima:** `1,02 / p`. Compensa si la cuota la alcanza.

## Comprobación

67.666 partidos de 21 ligas (agosto de 2016 a septiembre de 2026). Ajuste hasta junio de 2023 y prueba con 21.690 partidos posteriores.

- **Córners, tiros y tarjetas:** lo previsto y lo ocurrido se diferencian en unos 0 a 3 puntos. Mejora algo a usar solo la media de la liga. El histórico no trae cuotas de estos mercados, así que no se sabe si gana a las casas.
- **Ganador y goles:** el modelo propio acierta menos que las cuotas. Siguiéndolo a él solo se habría perdido entre un 6 % y un 15 %.
- **Más mercados de gol:** en 22.963 partidos desde julio de 2023, lo previsto y lo ocurrido se diferencian en unos 0 a 2 puntos por tramo. El histórico no trae las cuotas de estos mercados, así que no se sabe si gana a las casas.
- **Apostar a todo:** entre -6 % y -8 %.
- **Solo con un 2 % de ventaja al mejor precio de muchas casas:** +5,7 % (margen de error 4,5) en ganador y -1,1 % (margen de error 11,2) en goles. No es una prueba concluyente, y en una sola casa esos precios salen mucho menos.

Tras la prueba, los coeficientes de córners, tiros y tarjetas se recalcularon con todos los partidos desde julio de 2018.

El 65/35 y la parte de jugadores son decisiones prudentes, no valores ajustados.

Datos: [Club Football Match Data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025).

Solo para mayores de 18 años. No garantiza ganancias.
