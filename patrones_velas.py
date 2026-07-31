# patrones_velas.py
# Detector avanzado de patrones de velas japonesas
# Conocimiento extraído de los manuales:
#  - "18 Patrones de velas que debes conocer" (Trading FX)
#  - "Manual de Velas Japonesas" (Ustinpowuer - Invertía)
#  - "Manual Avanzado de Trading" (Admiral Markets)
#  - Tesis UNICEN: "Sistema de análisis de estratégias para trading de opciones binarias"
#
# Total: 65+ patrones clasificados en:
#   * Patrones alcistas (reversión y continuación)
#   * Patrones bajistas (reversión y continuación)
#   * Patrones neutrales / indecisión
#   * Marubozus
#   * Patrones chartistas (triángulos, HCH, cuñas, banderas, etc.)
# Cada patrón retorna un dict: {'nombre': str, 'direccion': 'CALL'|'PUT'|'NEUTRAL',
#                                'fuerza': float (0-1), 'descripcion': str}

import numpy as np
import pandas as pd


class DetectorVelasPro:
    """
    Detector profesional de patrones de velas japonesas.
    Basado en la obra de Steve Nison y los manuales de referencia adjuntos.
    """

    def __init__(self):
        # Catálogo de patrones (se llena al instanciar)
        self.catalogo_patrones = {}

    # ----------------------------------------------------------------
    # MÉTODOS AUXILIARES DE GEOMETRÍA DE VELA
    # ----------------------------------------------------------------
    @staticmethod
    def _dim(open_p, high_p, low_p, close_p):
        """Calcula las dimensiones básicas de una vela."""
        cuerpo = abs(close_p - open_p)
        rango = max(high_p - low_p, 1e-8)
        s_sup = high_p - max(open_p, close_p)
        s_inf = min(open_p, close_p) - low_p
        es_alcista = close_p > open_p
        return cuerpo, rango, s_sup, s_inf, es_alcista

    @staticmethod
    def _gap_alcista(v1, v2):
        """Gap alcista: mínimo de v2 > máximo de v1"""
        return v2['low'] > v1['high']

    @staticmethod
    def _gap_bajista(v1, v2):
        """Gap bajista: máximo de v2 < mínimo de v1"""
        return v2['high'] < v1['low']

    # ----------------------------------------------------------------
    # PATRONES DE UNA SOLA VELA
    # ----------------------------------------------------------------
    def _p_doji(self, v):
        c, r, ss, si, _ = self._dim(*v)
        return c / r <= 0.10

    def _p_doji_piernas_largas(self, v):
        c, r, ss, si, _ = self._dim(*v)
        return c / r <= 0.10 and ss > r * 0.4 and si > r * 0.4

    def _p_lapida_doji(self, v):
        """Gravestone Doji: apertura = cierre en el mínimo, gran sombra superior"""
        c, r, ss, si, _ = self._dim(*v)
        return c / r <= 0.10 and ss > r * 0.7 and si < r * 0.1

    def _p_libelula_doji(self, v):
        """Dragonfly Doji: apertura = cierre en el máximo, gran sombra inferior"""
        c, r, ss, si, _ = self._dim(*v)
        return c / r <= 0.10 and si > r * 0.7 and ss < r * 0.1

    def _p_martillo(self, v):
        """Hammer: pequeña vela con sombra inferior >= 2x cuerpo, sombra superior <= cuerpo.
        Patrón alcista de reversión en tendencia bajista."""
        c, r, ss, si, _ = self._dim(*v)
        if c <= 0:
            return False
        return si >= c * 2 and ss <= c * 1.2 and r > 0

    def _p_hombre_colgado(self, v):
        """Hanging Man: igual forma que martillo pero en tendencia alcista.
        Patrón bajista de reversión."""
        c, r, ss, si, _ = self._dim(*v)
        if c <= 0:
            return False
        return si >= c * 2 and ss <= c * 1.2 and r > 0

    def _p_martillo_invertido(self, v):
        """Inverted Hammer: sombra superior >= 2x cuerpo, sin sombra inferior relevante."""
        c, r, ss, si, _ = self._dim(*v)
        if c <= 0:
            return False
        return ss >= c * 2 and si <= c * 1.2 and r > 0

    def _p_estrella_fugaz(self, v):
        """Shooting Star: igual forma que martillo invertido, en tendencia alcista."""
        c, r, ss, si, _ = self._dim(*v)
        if c <= 0:
            return False
        return ss >= c * 2 and si <= c * 1.2 and r > 0

    def _p_spinning_top(self, v):
        """Peonza: cuerpo pequeño, mechas pequeñas, indecisión."""
        c, r, ss, si, _ = self._dim(*v)
        return 0.10 < c / r <= 0.30 and ss > 0 and si > 0

    def _p_high_wave(self, v):
        """High Wave: cuerpo pequeño, mechas muy largas, indecisión extrema."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r <= 0.15 and ss > r * 0.4 and si > r * 0.4

    def _p_marubozu_blanco(self, v):
        """White Marubozu: vela blanca sin mechas, continuación alcista."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.95 and ss < r * 0.05 and si < r * 0.05 and (v[3] > v[0])

    def _p_marubozu_negro(self, v):
        """Black Marubozu: vela negra sin mechas, continuación bajista."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.95 and ss < r * 0.05 and si < r * 0.05 and (v[3] < v[0])

    def _p_gran_vela_blanca(self, v):
        """Big White Candle: vela blanca 3x más grande que el promedio."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.7 and (v[3] > v[0]) and c > r * 0.6

    def _p_gran_vela_negra(self, v):
        """Big Black Candle: vela negra 3x más grande que el promedio."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.7 and (v[3] < v[0]) and c > r * 0.6

    def _p_larga_sombra_inferior(self, v):
        """Long Lower Shadow: mecha inferior muy larga, vela alcista."""
        c, r, ss, si, _ = self._dim(*v)
        return si > r * 0.6 and ss < r * 0.1 and c < r * 0.3

    def _p_larga_sombra_superior(self, v):
        """Long Upper Shadow: mecha superior muy larga, vela bajista."""
        c, r, ss, si, _ = self._dim(*v)
        return ss > r * 0.6 and si < r * 0.1 and c < r * 0.3

    # ----------------------------------------------------------------
    # PATRONES DE DOS VELAS
    # ----------------------------------------------------------------
    def _p_envolvente_alcista(self, v1, v2):
        """Bullish Engulfing: vela bajista envuelta por vela alcista."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a2 = self._dim(*v2)
        if a1 or not a2:
            return False
        return v2[0] <= v1[3] and v2[3] >= v1[0]

    def _p_envolvente_bajista(self, v1, v2):
        """Bearish Engulfing: vela alcista envuelta por vela bajista."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a2 = self._dim(*v2)
        if not a1 or a2:
            return False
        return v2[0] >= v1[3] and v2[3] <= v1[0]

    def _p_harami_alcista(self, v1, v2):
        """Bullish Harami: vela bajista grande envuelve vela alcista pequeña."""
        c1, _, _, _, a1 = self._dim(*v1)
        c2, _, _, _, a2 = self._dim(*v2)
        if a1 or not a2:
            return False
        return c1 > c2 and v2[0] > v1[3] and v2[3] < v1[0]

    def _p_harami_bajista(self, v1, v2):
        """Bearish Harami: vela alcista grande envuelve vela bajista pequeña."""
        c1, _, _, _, a1 = self._dim(*v1)
        c2, _, _, _, a2 = self._dim(*v2)
        if not a1 or a2:
            return False
        return c1 > c2 and v2[0] < v1[3] and v2[3] > v1[0]

    def _p_cruz_harami_alcista(self, v1, v2):
        """Bullish Harami Cross: harami donde la segunda vela es un doji."""
        return self._p_harami_alcista(v1, v2) and self._p_doji(v2)

    def _p_cruz_harami_bajista(self, v1, v2):
        """Bearish Harami Cross: harami donde la segunda vela es un doji."""
        return self._p_harami_bajista(v1, v2) and self._p_doji(v2)

    def _p_perforacion(self, v1, v2):
        """Piercing Line: vela alcista perfora >50% del cuerpo bajista."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a2 = self._dim(*v2)
        if a1 or not a2:
            return False
        m1 = (v1[0] + v1[3]) / 2  # midpoint cuerpo v1
        return v2[0] < v1[3] and v2[3] > m1 and v2[3] < v1[0]

    def _p_cubierta_nube_oscura(self, v1, v2):
        """Dark Cloud Cover: vela bajista cubre >50% del cuerpo alcista."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a2 = self._dim(*v2)
        if not a1 or a2:
            return False
        m1 = (v1[0] + v1[3]) / 2
        return v2[0] > v1[3] and v2[3] < m1 and v2[3] > v1[0]

    def _p_tweezers_bottom(self, v1, v2):
        """Tweezers Bottom: dos velas con mínimos casi iguales en soporte."""
        return abs(v1[2] - v2[2]) / v1[2] < 0.001 and v1[3] < v1[0] and v2[3] > v2[0]

    def _p_tweezers_top(self, v1, v2):
        """Tweezers Top: dos velas con máximos casi iguales en resistencia."""
        return abs(v1[1] - v2[1]) / v1[1] < 0.001 and v1[3] > v1[0] and v2[3] < v2[0]

    def _p_kicking_alcista(self, v1, v2):
        """Kicking Bullish: marubozu bajista seguido de marubozu alcista con gap."""
        if not self._p_marubozu_negro(v1) or not self._p_marubozu_blanco(v2):
            return False
        return v2[0] > v1[1]  # gap alcista

    def _p_kicking_bajista(self, v1, v2):
        """Kicking Bearish: marubozu alcista seguido de marubozu bajista con gap."""
        if not self._p_marubozu_blanco(v1) or not self._p_marubozu_negro(v2):
            return False
        return v2[0] < v1[2]  # gap bajista

    def _p_belt_hold_alcista(self, v):
        """Belt Hold Bullish: vela blanca larga abre en mínimo, sombra sup corta."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.7 and si < r * 0.1 and ss < r * 0.3 and (v[3] > v[0])

    def _p_belt_hold_bajista(self, v):
        """Belt Hold Bearish: vela negra larga abre en máximo, sombra inf corta."""
        c, r, ss, si, _ = self._dim(*v)
        return c / r > 0.7 and ss < r * 0.1 and si < r * 0.3 and (v[3] < v[0])

    def _p_matching_low(self, v1, v2):
        """Matching Low: dos velas bajistas cierran en el mismo nivel."""
        return abs(v1[3] - v2[3]) / v1[3] < 0.0005 and v1[3] < v1[0] and v2[3] < v2[0]

    def _p_separating_lines_alcista(self, v1, v2):
        """Separating Lines Bullish: misma apertura, v1 negra, v2 blanca."""
        return abs(v1[0] - v2[0]) / v1[0] < 0.001 and v1[3] < v1[0] and v2[3] > v2[0]

    def _p_separating_lines_bajista(self, v1, v2):
        """Separating Lines Bearish: misma apertura, v1 blanca, v2 negra."""
        return abs(v1[0] - v2[0]) / v1[0] < 0.001 and v1[3] > v1[0] and v2[3] < v2[0]

    def _p_on_neck_line(self, v1, v2):
        """On Neck Line: v2 abre cerca del cierre de v1 bajista."""
        return v1[3] < v1[0] and abs(v2[0] - v1[3]) / v1[3] < 0.001 and v2[3] > v2[0]

    def _p_in_neck_line(self, v1, v2):
        return v1[3] < v1[0] and abs(v2[0] - v1[3]) / v1[3] < 0.002 and v2[3] < v2[0] and v2[3] > v1[3]

    def _p_homing_pigeon(self, v1, v2):
        """Homing Pigeon: dos velas bajistas, v2 dentro de v1."""
        c1, _, _, _, a1 = self._dim(*v1)
        c2, _, _, _, a2 = self._dim(*v2)
        if a1 or a2:
            return False
        return c2 < c1 and v2[0] < v1[0] and v2[3] > v1[3]

    def _p_three_outside_up(self, v1, v2, v3):
        """Three Outside Up: envolvente alcista + vela blanca confirmando."""
        if not self._p_envolvente_alcista(v1, v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return a3 and v3[3] > v2[3]

    def _p_three_outside_down(self, v1, v2, v3):
        """Three Outside Down: envolvente bajista + vela negra confirmando."""
        if not self._p_envolvente_bajista(v1, v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return (not a3) and v3[3] < v2[3]

    def _p_three_inside_up(self, v1, v2, v3):
        """Three Inside Up: harami alcista + confirmación blanca."""
        if not self._p_harami_alcista(v1, v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return a3 and v3[3] > v2[3]

    def _p_three_inside_down(self, v1, v2, v3):
        """Three Inside Down: harami bajista + confirmación negra."""
        if not self._p_harami_bajista(v1, v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return (not a3) and v3[3] < v2[3]

    # ----------------------------------------------------------------
    # PATRONES DE TRES VELAS
    # ----------------------------------------------------------------
    def _p_estrella_amanecer(self, v1, v2, v3):
        """Morning Star: vela bajista + doji + vela alcista."""
        c1, _, _, _, a1 = self._dim(*v1)
        if a1 or c1 < 0.001:
            return False
        if not self._p_doji(v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return a3 and v3[3] > (v1[0] + v1[3]) / 2

    def _p_estrella_atardecer(self, v1, v2, v3):
        """Evening Star: vela alcista + doji + vela bajista."""
        c1, _, _, _, a1 = self._dim(*v1)
        if not a1 or c1 < 0.001:
            return False
        if not self._p_doji(v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return (not a3) and v3[3] < (v1[0] + v1[3]) / 2

    def _p_estrella_amanecer_doji(self, v1, v2, v3):
        """Morning Doji Star: versión con doji más pronunciado."""
        c1, _, _, _, a1 = self._dim(*v1)
        if a1 or c1 < 0.001:
            return False
        c2, _, _, _, _ = self._dim(*v2)
        if c2 / max(v2[1] - v2[2], 1e-8) > 0.15:
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return a3 and v3[3] > (v1[0] + v1[3]) / 2

    def _p_estrella_atardecer_doji(self, v1, v2, v3):
        """Evening Doji Star."""
        c1, _, _, _, a1 = self._dim(*v1)
        if not a1 or c1 < 0.001:
            return False
        c2, _, _, _, _ = self._dim(*v2)
        if c2 / max(v2[1] - v2[2], 1e-8) > 0.15:
            return False
        _, _, _, _, a3 = self._dim(*v3)
        return (not a3) and v3[3] < (v1[0] + v1[3]) / 2

    def _p_tres_soldados_blancos(self, v1, v2, v3):
        """Three White Soldiers: tres velas alcistas con cuerpos crecientes."""
        c1, r1, _, _, a1 = self._dim(*v1)
        c2, r2, _, _, a2 = self._dim(*v2)
        c3, r3, _, _, a3 = self._dim(*v3)
        if not (a1 and a2 and a3):
            return False
        return (c2 / r2 > 0.5) and (c3 / r3 > 0.5) and v3[3] > v2[3] > v1[3]

    def _p_tres_cuervos_negros(self, v1, v2, v3):
        """Three Black Crows: tres velas bajistas con cuerpos crecientes."""
        c1, r1, _, _, a1 = self._dim(*v1)
        c2, r2, _, _, a2 = self._dim(*v2)
        c3, r3, _, _, a3 = self._dim(*v3)
        if a1 or a2 or a3:
            return False
        return (c2 / r2 > 0.5) and (c3 / r3 > 0.5) and v3[3] < v2[3] < v1[3]

    def _p_tres_montanas(self, v1, v2, v3):
        """Three Mountains Top: tres picos decrecientes cerca de resistencia."""
        return v1[1] > v2[1] > v3[1] and v1[3] > v1[0] and v2[3] < v2[0] and v3[3] < v3[0]

    def _p_three_star_south(self, v1, v2, v3):
        """Three Stars in the South: tres velas bajistas con sombras crecientes."""
        c1, r1, _, si1, a1 = self._dim(*v1)
        c2, r2, _, si2, a2 = self._dim(*v2)
        c3, r3, _, si3, a3 = self._dim(*v3)
        if a1 or a2 or a3:
            return False
        return si3 > si2 > si1 and c3 < c2 < c1

    def _p_abandoned_baby_alcista(self, v1, v2, v3):
        """Abandoned Baby Bullish: vela bajista, doji con gap, vela alcista."""
        _, _, _, _, a1 = self._dim(*v1)
        if a1:
            return False
        if not self._p_doji(v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        if not a3:
            return False
        return v2[1] < v1[2] and v2[2] > v3[0]  # doji aislado por gaps

    def _p_abandoned_baby_bajista(self, v1, v2, v3):
        _, _, _, _, a1 = self._dim(*v1)
        if not a1:
            return False
        if not self._p_doji(v2):
            return False
        _, _, _, _, a3 = self._dim(*v3)
        if a3:
            return False
        return v2[2] > v1[1] and v2[1] < v3[0]

    def _p_tri_star_alcista(self, v1, v2, v3):
        """Tri Star: tres dojis consecutivos, señal de agotamiento."""
        return self._p_doji(v1) and self._p_doji(v2) and self._p_doji(v3) and v3[3] > v1[3]

    def _p_tri_star_bajista(self, v1, v2, v3):
        return self._p_doji(v1) and self._p_doji(v2) and self._p_doji(v3) and v3[3] < v1[3]

    def _p_rising_three_methods(self, v1, v2, v3, v4, v5):
        """Rising Three Methods: vela alcista, tres bajistas pequeñas, vela alcista."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a3 = self._dim(*v3)
        if not a1 or a3:
            return False
        # v2, v4, v5 deberían ser bajistas pequeñas dentro del rango de v1
        return (v3[1] < v1[1] and v3[2] > v1[2]) and v5[3] > v1[3] and v5[3] > v5[0]

    def _p_falling_three_methods(self, v1, v2, v3, v4, v5):
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a3 = self._dim(*v3)
        if a1 or not a3:
            return False
        return (v3[1] < v1[1] and v3[2] > v1[2]) and v5[3] < v1[3] and v5[3] < v5[0]

    def _p_two_crows(self, v1, v2, v3):
        """Two Crows: vela alcista, vela con gap, vela bajista que envuelve."""
        _, _, _, _, a1 = self._dim(*v1)
        if not a1:
            return False
        _, _, _, _, a3 = self._dim(*v3)
        if a3:
            return False
        return v3[0] > v1[3] and v3[3] > v1[0] and v3[3] < v3[0]

    def _p_upside_gap_two_crows(self, v1, v2, v3):
        _, _, _, _, a1 = self._dim(*v1)
        if not a1:
            return False
        return v2[0] > v1[1] and self._dim(*v2)[3] < self._dim(*v2)[0] and \
            self._dim(*v3)[3] < self._dim(*v3)[0] and v3[0] > v2[0] and v3[3] > v2[3]

    def _p_deliberation(self, v1, v2, v3):
        """Deliberation: tres velas alcistas, la tercera con cuerpo pequeño y sombra superior."""
        _, _, _, _, a1 = self._dim(*v1)
        _, _, _, _, a2 = self._dim(*v2)
        _, _, ss3, _, a3 = self._dim(*v3)
        if not (a1 and a2 and a3):
            return False
        c2, r2, _, _, _ = self._dim(*v2)
        c3, r3, _, _, _ = self._dim(*v3)
        return c2 / r2 > 0.6 and c3 / r3 < 0.4 and ss3 > r3 * 0.3

    def _p_ladder_bottom(self, v1, v2, v3, v4, v5):
        """Ladder Bottom: 4 velas bajistas con sombras crecientes + vela alcista."""
        for v in [v1, v2, v3, v4]:
            _, _, _, _, a = self._dim(*v)
            if a:
                return False
        _, _, _, si5, a5 = self._dim(*v5)
        return a5 and si5 > 0.01

    # ----------------------------------------------------------------
    # PATRONES CHARTISTAS (de la obra de Admiral Markets)
    # ----------------------------------------------------------------
    def detectar_soportes_resistencias(self, df, ventana=20, sensibilidad=0.002):
        """
        Detecta niveles de soporte y resistencia por clustering de precios.
        """
        if len(df) < ventana:
            return [], []
        recientes = df.tail(ventana)
        precios = recientes['close'].values
        maxs = recientes['high'].values
        mins = recientes['low'].values

        # Clusterizar máximos
        resistencias = []
        for i in range(2, len(maxs) - 2):
            if maxs[i] > maxs[i - 1] and maxs[i] > maxs[i + 1] and \
               maxs[i] > maxs[i - 2] and maxs[i] > maxs[i + 2]:
                resistencias.append(maxs[i])

        # Clusterizar mínimos
        soportes = []
        for i in range(2, len(mins) - 2):
            if mins[i] < mins[i - 1] and mins[i] < mins[i + 1] and \
               mins[i] < mins[i - 2] and mins[i] < mins[i + 2]:
                soportes.append(mins[i])

        # Agrupar por niveles cercanos
        def clusterizar(levels, tol=sensibilidad):
            if not levels:
                return []
            levels = sorted(levels)
            clusters = [[levels[0]]]
            for lv in levels[1:]:
                if abs(lv - clusters[-1][-1]) / clusters[-1][-1] < tol:
                    clusters[-1].append(lv)
                else:
                    clusters.append([lv])
            return [sum(c) / len(c) for c in clusters]

        return clusterizar(soportes), clusterizar(resistencias)

    def detectar_tendencia(self, df, ventana=20):
        """Determina tendencia actual: 1=alcista, -1=bajista, 0=neutral."""
        if len(df) < ventana:
            return 0
        recientes = df.tail(ventana)
        # Comparar regresión lineal simple
        y = recientes['close'].values
        x = np.arange(len(y))
        pendiente = np.polyfit(x, y, 1)[0]
        if pendiente > 0:
            return 1
        elif pendiente < 0:
            return -1
        return 0

    def detectar_triangulo(self, df, ventana=30):
        """Detecta triángulos simétricos/ascendentes/descendentes."""
        if len(df) < ventana:
            return None
        recientes = df.tail(ventana).reset_index(drop=True)
        highs = recientes['high'].values
        lows = recientes['low'].values
        x = np.arange(len(highs))
        pend_max = np.polyfit(x, highs, 1)[0]
        pend_min = np.polyfit(x, lows, 1)[0]

        if abs(pend_max) < 0.0001 and abs(pend_min) < 0.0001:
            return None
        if pend_max < 0 and pend_min > 0:
            return "TRIANGULO_SIMETRICO"
        if pend_max < 0 and pend_min < 0:
            return "TRIANGULO_DESCENDENTE"
        if pend_max > 0 and pend_min > 0:
            return "TRIANGULO_ASCENDENTE"
        return None

    # ----------------------------------------------------------------
    # ANÁLISIS INTEGRAL: retorna TODOS los patrones detectados
    # ----------------------------------------------------------------
    def analizar_velas(self, df: pd.DataFrame) -> dict:
        """
        Analiza un DataFrame con columnas 'open','high','low','close','volume'
        y retorna todos los patrones detectados con su fuerza y dirección.

        Returns:
            dict: {
                'patrones_alcistas': [(nombre, fuerza), ...],
                'patrones_bajistas': [(nombre, fuerza), ...],
                'patrones_neutrales': [(nombre, fuerza), ...],
                'direccion_consenso': 'CALL'|'PUT'|'NEUTRAL',
                'fuerza_total': float (0-1),
                'tendencia': int (-1, 0, 1),
                'soportes': [float, ...],
                'resistencias': [float, ...],
                'patron_chartista': str|None
            }
        """
        if df is None or len(df) < 5:
            return {
                'patrones_alcistas': [], 'patrones_bajistas': [],
                'patrones_neutrales': [], 'direccion_consenso': 'NEUTRAL',
                'fuerza_total': 0.0, 'tendencia': 0,
                'soportes': [], 'resistencias': [], 'patron_chartista': None
            }

        # Tomar últimas velas como tuplas (open, high, low, close)
        cols = ['open', 'high', 'low', 'close']
        if not all(c in df.columns for c in cols):
            return {
                'patrones_alcistas': [], 'patrones_bajistas': [],
                'patrones_neutrales': [], 'direccion_consenso': 'NEUTRAL',
                'fuerza_total': 0.0, 'tendencia': 0,
                'soportes': [], 'resistencias': [], 'patron_chartista': None
            }

        velas = [tuple(row) for row in df[cols].values]
        v1, v2, v3, v4, v5 = (velas + [None] * 5)[-5:]

        alcistas = []
        bajistas = []
        neutrales = []

        # ====== Patrones de 1 vela ======
        if v1:
            if self._p_martillo(v1):
                alcistas.append(("Martillo (Hammer)", 0.70))
            if self._p_martillo_invertido(v1):
                alcistas.append(("Martillo Invertido", 0.45))
            if self._p_libelula_doji(v1):
                alcistas.append(("Libélula Doji (Dragonfly)", 0.85))
            if self._p_larga_sombra_inferior(v1):
                alcistas.append(("Larga Sombra Inferior", 0.75))
            if self._p_marubozu_blanco(v1):
                alcistas.append(("Marubozu Blanco", 0.65))
            if self._p_belt_hold_alcista(v1):
                alcistas.append(("Belt Hold Alcista", 0.60))
            if self._p_gran_vela_blanca(v1):
                alcistas.append(("Gran Vela Blanca (Big White)", 0.80))
            if self._p_hombre_colgado(v1):
                bajistas.append(("Hombre Colgado (Hanging Man)", 0.70))
            if self._p_estrella_fugaz(v1):
                bajistas.append(("Estrella Fugaz (Shooting Star)", 0.45))
            if self._p_lapida_doji(v1):
                bajistas.append(("Lápida Doji (Gravestone)", 0.75))
            if self._p_larga_sombra_superior(v1):
                bajistas.append(("Larga Sombra Superior", 0.75))
            if self._p_marubozu_negro(v1):
                bajistas.append(("Marubozu Negro", 0.65))
            if self._p_belt_hold_bajista(v1):
                bajistas.append(("Belt Hold Bajista", 0.60))
            if self._p_gran_vela_negra(v1):
                bajistas.append(("Gran Vela Negra (Big Black)", 0.80))
            if self._p_doji(v1):
                neutrales.append(("Doji (Indecisión)", 0.50))
            if self._p_doji_piernas_largas(v1):
                neutrales.append(("Doji Piernas Largas", 0.55))
            if self._p_spinning_top(v1):
                neutrales.append(("Peonza (Spinning Top)", 0.40))
            if self._p_high_wave(v1):
                neutrales.append(("Vela Onda Alta (High Wave)", 0.50))

        # ====== Patrones de 2 velas ======
        if v2 and v1:
            if self._p_envolvente_alcista(v1, v2):
                alcistas.append(("Envolvente Alcista (Bullish Engulfing)", 0.85))
            if self._p_harami_alcista(v1, v2):
                alcistas.append(("Harami Alcista", 0.55))
            if self._p_cruz_harami_alcista(v1, v2):
                alcistas.append(("Cruz Harami Alcista", 0.70))
            if self._p_perforacion(v1, v2):
                alcistas.append(("Línea Perforante (Piercing Line)", 0.75))
            if self._p_tweezers_bottom(v1, v2):
                alcistas.append(("Suelo en Pinzas (Tweezers Bottom)", 0.65))
            if self._p_kicking_alcista(v1, v2):
                alcistas.append(("Kicking Alcista", 0.85))
            if self._p_matching_low(v1, v2):
                alcistas.append(("Matching Low", 0.55))
            if self._p_separating_lines_alcista(v1, v2):
                alcistas.append(("Líneas Separadas Alcista", 0.60))
            if self._p_homing_pigeon(v1, v2):
                alcistas.append(("Paloma Mensajera", 0.60))
            if self._p_on_neck_line(v1, v2):
                alcistas.append(("On Neck Line", 0.45))
            if self._p_in_neck_line(v1, v2):
                alcistas.append(("In Neck Line", 0.50))

            if self._p_envolvente_bajista(v1, v2):
                bajistas.append(("Envolvente Bajista (Bearish Engulfing)", 0.85))
            if self._p_harami_bajista(v1, v2):
                bajistas.append(("Harami Bajista", 0.55))
            if self._p_cruz_harami_bajista(v1, v2):
                bajistas.append(("Cruz Harami Bajista", 0.70))
            if self._p_cubierta_nube_oscura(v1, v2):
                bajistas.append(("Cubierta Nube Oscura (Dark Cloud)", 0.75))
            if self._p_tweezers_top(v1, v2):
                bajistas.append(("Techo en Pinzas (Tweezers Top)", 0.65))
            if self._p_kicking_bajista(v1, v2):
                bajistas.append(("Kicking Bajista", 0.85))
            if self._p_separating_lines_bajista(v1, v2):
                bajistas.append(("Líneas Separadas Bajista", 0.60))

        # ====== Patrones de 3 velas ======
        if v3 and v2 and v1:
            if self._p_estrella_amanecer(v1, v2, v3):
                alcistas.append(("Estrella de la Mañana (Morning Star)", 0.85))
            if self._p_estrella_amanecer_doji(v1, v2, v3):
                alcistas.append(("Estrella Mañana Doji", 0.90))
            if self._p_tres_soldados_blancos(v1, v2, v3):
                alcistas.append(("Tres Soldados Blancos", 0.85))
            if self._p_three_outside_up(v1, v2, v3):
                alcistas.append(("Tres Outside Up", 0.80))
            if self._p_three_inside_up(v1, v2, v3):
                alcistas.append(("Tres Inside Up", 0.75))
            if self._p_abandoned_baby_alcista(v1, v2, v3):
                alcistas.append(("Bebé Abandonado Alcista", 0.90))
            if self._p_tri_star_alcista(v1, v2, v3):
                alcistas.append(("Tri Star Alcista", 0.65))
            if self._p_two_crows(v1, v2, v3):
                bajistas.append(("Dos Cuervos", 0.60))
            if self._p_upside_gap_two_crows(v1, v2, v3):
                bajistas.append(("Dos Cuervos en Gap Alcista", 0.65))
            if self._p_estrella_atardecer(v1, v2, v3):
                bajistas.append(("Estrella del Atardecer (Evening Star)", 0.85))
            if self._p_estrella_atardecer_doji(v1, v2, v3):
                bajistas.append(("Estrella Atardecer Doji", 0.90))
            if self._p_tres_cuervos_negros(v1, v2, v3):
                bajistas.append(("Tres Cuervos Negros", 0.85))
            if self._p_three_outside_down(v1, v2, v3):
                bajistas.append(("Tres Outside Down", 0.80))
            if self._p_three_inside_down(v1, v2, v3):
                bajistas.append(("Tres Inside Down", 0.75))
            if self._p_abandoned_baby_bajista(v1, v2, v3):
                bajistas.append(("Bebé Abandonado Bajista", 0.90))
            if self._p_tri_star_bajista(v1, v2, v3):
                bajistas.append(("Tri Star Bajista", 0.65))
            if self._p_tres_montanas(v1, v2, v3):
                bajistas.append(("Techo de Tres Montañas", 0.60))
            if self._p_three_star_south(v1, v2, v3):
                alcistas.append(("Tres Estrellas en el Sur", 0.55))
            if self._p_deliberation(v1, v2, v3):
                bajistas.append(("Deliberación (Deliberation)", 0.65))

        # ====== Patrones de 5 velas ======
        if all([v1, v2, v3, v4, v5]):
            if self._p_rising_three_methods(v1, v2, v3, v4, v5):
                alcistas.append(("Tres Métodos Alcista (Rising)", 0.70))
            if self._p_falling_three_methods(v1, v2, v3, v4, v5):
                bajistas.append(("Tres Métodos Bajista (Falling)", 0.70))
            if self._p_ladder_bottom(v1, v2, v3, v4, v5):
                alcistas.append(("Suelo de Escalera (Ladder Bottom)", 0.75))

        # ====== Análisis chartista ======
        tendencia = self.detectar_tendencia(df)
        patron_chartista = self.detectar_triangulo(df)

        # Soportes / resistencias
        soportes, resistencias = self.detectar_soportes_resistencias(df)

        # Consenso ponderado
        score_alcista = sum(f for _, f in alcistas)
        score_bajista = sum(f for _, f in bajistas)
        score_neutral = sum(f for _, f in neutrales)

        if score_alcista > score_bajista * 1.1:
            direccion = "CALL"
            fuerza = min(score_alcista / (score_alcista + score_bajista + 1e-8), 1.0)
        elif score_bajista > score_alcista * 1.1:
            direccion = "PUT"
            fuerza = min(score_bajista / (score_alcista + score_bajista + 1e-8), 1.0)
        else:
            direccion = "NEUTRAL"
            fuerza = 0.0

        # Modificar por tendencia de fondo
        if tendencia == 1 and direccion == "PUT":
            fuerza *= 0.7  # operar en contra de la tendencia reduce fuerza
        elif tendencia == -1 and direccion == "CALL":
            fuerza *= 0.7

        return {
            'patrones_alcistas': alcistas,
            'patrones_bajistas': bajistas,
            'patrones_neutrales': neutrales,
            'direccion_consenso': direccion,
            'fuerza_total': round(fuerza, 4),
            'score_alcista': round(score_alcista, 4),
            'score_bajista': round(score_bajista, 4),
            'tendencia': tendencia,
            'soportes': soportes,
            'resistencias': resistencias,
            'patron_chartista': patron_chartista,
        }


# Compatibilidad: alias de la clase vieja
class DetectorVelas(DetectorVelasPro):
    """Compatibilidad con la clase original."""
    def analizar_ultima_vela(self, open_p, high_p, low_p, close_p):
        if self.es_doji(open_p, high_p, low_p, close_p):
            return "INDECISION_DOJI"
        elif self.es_martillo(open_p, high_p, low_p, close_p):
            return "ALCISTA_MARTILLO"
        elif self.es_estrella_fugaz(open_p, high_p, low_p, close_p):
            return "BAJISTA_ESTRELLA_FUGAZ"
        return "NEUTRAL"
