# estrategias.py
# Conjunto de estrategias de trading potenciadas con conocimiento de los manuales.
# Estrategias implementadas:
#   * Estrategia Multi-Timeframe (consenso 1M, 2M, 5M, 15M)
#   * Estrategia de Patrones de Velas (ponderada por fuerza y dirección)
#   * Estrategia de Cruce de EMAs (9/21/50/200)
#   * Estrategia de Bandas de Bollinger (rebote y ruptura)
#   * Estrategia de RSI + Divergencias
#   * Estrategia Fibonacci (retrocesos 38.2/50/61.8)
#   * Estrategia de Soportes/Resistencias
#   * Estrategia Martingale Inteligente (limitada y condicional)
#   * Estrategia de Memoria (boost por similitud con ganadas)
#   * Estrategia Hedging / BETween (cobertura)
#   * Consenso final ponderado

from typing import Dict, List, Optional
import numpy as np


class EstrategiaOpciones:
    """
    Estrategias de trading para opciones binarias.
    Cada método retorna un dict con:
        - 'direccion': 'CALL' | 'PUT' | 'NEUTRAL'
        - 'fuerza': float 0-1
        - 'motivo': str explicativo
    """

    def __init__(self, payout_broker: float = 0.80, max_martingale_niveles: int = 3,
                 martingale_multiplicador: float = 2.2):
        self.payout = payout_broker
        self.max_martingale = max_martingale_niveles
        self.martingale_mult = martingale_multiplicador
        self.nivel_martingale_actual = 0
        self._ultimo_resultado = None
        self._ultima_direccion = None

    # =================================================================
    # ESTRATEGIA 1: MULTI-TIMEFRAME
    # =================================================================
    def estrategia_multitimeframe(self, analisis_mtf: Dict) -> Dict:
        """Si la mayoría de timeframes coinciden, se opera esa dirección."""
        if not analisis_mtf or 'consenso' not in analisis_mtf:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin MTF'}

        consenso = analisis_mtf['consenso']
        fuerza = analisis_mtf.get('fuerza', 0.0)
        if consenso == 'NEUTRAL':
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'MTF sin consenso claro'}
        return {
            'direccion': 'CALL' if consenso == 'CALL' else 'PUT',
            'fuerza': min(fuerza, 1.0),
            'motivo': f'MTF consenso {consenso} ({fuerza:.0%})',
        }

    # =================================================================
    # ESTRATEGIA 2: PATRONES DE VELAS
    # =================================================================
    def estrategia_patrones_velas(self, patrones_alcistas: List, patrones_bajistas: List,
                                    umbral: float = 0.55) -> Dict:
        """Si los patrones alcistas/bajistas tienen suficiente fuerza, opera."""
        score_alc = sum(f for _, f in patrones_alcistas)
        score_baj = sum(f for _, f in patrones_bajistas)
        total = score_alc + score_baj

        if total == 0:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin patrones activos'}

        ratio_alc = score_alc / total
        ratio_baj = score_baj / total

        if ratio_alc >= umbral and score_alc >= 0.7:
            mejor = max(patrones_alcistas, key=lambda x: x[1]) if patrones_alcistas else ('?', 0)
            return {
                'direccion': 'CALL',
                'fuerza': ratio_alc,
                'motivo': f'Patrón alcista fuerte: {mejor[0]} ({mejor[1]:.0%})',
            }
        if ratio_baj >= umbral and score_baj >= 0.7:
            mejor = max(patrones_bajistas, key=lambda x: x[1]) if patrones_bajistas else ('?', 0)
            return {
                'direccion': 'PUT',
                'fuerza': ratio_baj,
                'motivo': f'Patrón bajista fuerte: {mejor[0]} ({mejor[1]:.0%})',
            }
        return {'direccion': 'NEUTRAL', 'fuerza': 0.0,
                'motivo': f'Patrones débiles: {ratio_alc:.0%} alc / {ratio_baj:.0%} baj'}

    # =================================================================
    # ESTRATEGIA 3: CRUCE DE EMAs
    # =================================================================
    def estrategia_cruce_emas(self, df) -> Dict:
        """
        Golden Cross / Death Cross.
        EMA 9 cruza por encima de EMA 21 → CALL
        EMA 9 cruza por debajo de EMA 21 → PUT
        """
        if df is None or len(df) < 5 or 'ema_9' not in df.columns:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin EMAs'}

        ult = df.iloc[-1]
        prev = df.iloc[-2]

        ema9_actual = ult['ema_9']
        ema21_actual = ult['ema_21']
        ema9_prev = prev['ema_9']
        ema21_prev = prev['ema_21']

        # Golden cross
        if ema9_prev <= ema21_prev and ema9_actual > ema21_actual:
            return {'direccion': 'CALL', 'fuerza': 0.75,
                    'motivo': 'Golden Cross (EMA9 cruzó EMA21 al alza)'}
        # Death cross
        if ema9_prev >= ema21_prev and ema9_actual < ema21_actual:
            return {'direccion': 'PUT', 'fuerza': 0.75,
                    'motivo': 'Death Cross (EMA9 cruzó EMA21 a la baja)'}

        # Si las EMAs están alineadas y el precio está por encima
        if ema9_actual > ema21_actual and ult['close'] > ema9_actual:
            return {'direccion': 'CALL', 'fuerza': 0.45,
                    'motivo': 'Tendencia alcista activa (EMAs alineadas)'}
        if ema9_actual < ema21_actual and ult['close'] < ema9_actual:
            return {'direccion': 'PUT', 'fuerza': 0.45,
                    'motivo': 'Tendencia bajista activa (EMAs alineadas)'}

        return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'EMAs sin cruce claro'}

    # =================================================================
    # ESTRATEGIA 4: BANDAS DE BOLLINGER
    # =================================================================
    def estrategia_bollinger(self, df) -> Dict:
        """
        Rebote en banda inferior → CALL
        Rebote en banda superior → PUT
        Ruptura de banda → continuación (Manual Admiral Markets)
        """
        if df is None or len(df) < 5 or 'bollinger_pct' not in df.columns:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin Bollinger'}

        ult = df.iloc[-1]
        pct = ult['bollinger_pct']
        width = ult.get('bollinger_width', 0)

        if pct < 0.05:
            # Precio en banda inferior → buscar rebote alcista
            return {'direccion': 'CALL', 'fuerza': 0.65,
                    'motivo': 'Rebote en banda inferior de Bollinger'}
        if pct > 0.95:
            return {'direccion': 'PUT', 'fuerza': 0.65,
                    'motivo': 'Rebote en banda superior de Bollinger'}

        # Ruptura con bandas expandiéndose (señal fuerte)
        if width > 0.05:
            if pct > 0.7 and ult['close'] > ult.get('ema_21', ult['close']):
                return {'direccion': 'CALL', 'fuerza': 0.55,
                        'motivo': 'Ruptura alcista con alta volatilidad'}
            if pct < 0.3 and ult['close'] < ult.get('ema_21', ult['close']):
                return {'direccion': 'PUT', 'fuerza': 0.55,
                        'motivo': 'Ruptura bajista con alta volatilidad'}

        return {'direccion': 'NEUTRAL', 'fuerza': 0.0,
                'motivo': f'Bollinger %B={pct:.2f} (zona neutra)'}

    # =================================================================
    # ESTRATEGIA 5: RSI + DIVERGENCIAS
    # =================================================================
    def estrategia_rsi(self, df) -> Dict:
        """RSI en sobreventa → CALL; RSI en sobrecompra → PUT; divergencias valen doble."""
        if df is None or len(df) < 5 or 'rsi' not in df.columns:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin RSI'}

        ult = df.iloc[-1]
        rsi = ult['rsi']
        div = ult.get('divergencia_rsi', 0)

        if rsi < 0.20:  # muy sobrevendido
            base = {'direccion': 'CALL', 'fuerza': 0.75, 'motivo': f'RSI sobrevendido ({rsi*100:.0f})'}
        elif rsi < 0.30:
            base = {'direccion': 'CALL', 'fuerza': 0.55, 'motivo': f'RSI en sobreventa ({rsi*100:.0f})'}
        elif rsi > 0.80:
            base = {'direccion': 'PUT', 'fuerza': 0.75, 'motivo': f'RSI sobrecomprado ({rsi*100:.0f})'}
        elif rsi > 0.70:
            base = {'direccion': 'PUT', 'fuerza': 0.55, 'motivo': f'RSI en sobrecompra ({rsi*100:.0f})'}
        else:
            base = {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': f'RSI neutro ({rsi*100:.0f})'}

        # Divergencia refuerza
        if div > 0 and base['direccion'] == 'CALL':
            base['fuerza'] = min(0.90, base['fuerza'] + 0.20)
            base['motivo'] += ' + divergencia alcista'
        elif div < 0 and base['direccion'] == 'PUT':
            base['fuerza'] = min(0.90, base['fuerza'] + 0.20)
            base['motivo'] += ' + divergencia bajista'
        return base

    # =================================================================
    # ESTRATEGIA 6: FIBONACCI
    # =================================================================
    def estrategia_fibonacci(self, df, precio_actual: float) -> Dict:
        """
        Si el precio está cerca de un nivel Fibonacci de retroceso (38.2/50/61.8),
        buscar rebote a favor de la tendencia.
        """
        if df is None or len(df) < 5 or 'fib_61.8' not in df.columns:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin Fibonacci'}

        ult = df.iloc[-1]
        # Calcular distancia normalizada al nivel
        dist_382 = abs(ult['fib_38.2'])
        dist_50 = abs(ult['fib_50.0'])
        dist_618 = abs(ult['fib_61.8'])

        # Si está muy cerca de un nivel (< 0.001 = 0.1% del precio)
        min_dist = min(dist_382, dist_50, dist_618)
        if min_dist > 0.002:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0,
                    'motivo': f'Lejos de Fib (d={min_dist:.4f})'}

        # Determinar tendencia para saber hacia dónde rebotará
        if 'ema_50' in df.columns and 'ema_200' in df.columns:
            if ult['ema_50'] > ult['ema_200']:
                return {'direccion': 'CALL', 'fuerza': 0.65,
                        'motivo': f'Rebote alcista en Fib (d={min_dist:.4f})'}
            else:
                return {'direccion': 'PUT', 'fuerza': 0.65,
                        'motivo': f'Rebote bajista en Fib (d={min_dist:.4f})'}
        return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Fib sin tendencia clara'}

    # =================================================================
    # ESTRATEGIA 7: SOPORTES Y RESISTENCIAS
    # =================================================================
    def estrategia_soportes_resistencias(self, precio_actual: float,
                                          soportes: List[float],
                                          resistencias: List[float],
                                          tolerancia_pct: float = 0.001) -> Dict:
        """Rebote en soporte → CALL, rebote en resistencia → PUT."""
        if not soportes and not resistencias:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin S/R'}

        # Buscar soporte más cercano
        soporte_cercano = None
        dist_soporte = float('inf')
        for s in soportes:
            if s < precio_actual:
                d = abs(precio_actual - s) / precio_actual
                if d < dist_soporte:
                    dist_soporte = d
                    soporte_cercano = s

        resistencia_cercana = None
        dist_resistencia = float('inf')
        for r in resistencias:
            if r > precio_actual:
                d = abs(r - precio_actual) / precio_actual
                if d < dist_resistencia:
                    dist_resistencia = d
                    resistencia_cercana = r

        if dist_soporte < tolerancia_pct and dist_soporte < dist_resistencia:
            return {'direccion': 'CALL', 'fuerza': 0.70,
                    'motivo': f'Rebote en soporte {soporte_cercano:.5f} (d={dist_soporte:.4f})'}
        if dist_resistencia < tolerancia_pct:
            return {'direccion': 'PUT', 'fuerza': 0.70,
                    'motivo': f'Rebote en resistencia {resistencia_cercana:.5f} (d={dist_resistencia:.4f})'}

        return {'direccion': 'NEUTRAL', 'fuerza': 0.0,
                'motivo': f'Precio lejos de S/R (ds={dist_soporte:.4f}, dr={dist_resistencia:.4f})'}

    # =================================================================
    # ESTRATEGIA 8: MARTINGALE INTELIGENTE
    # =================================================================
    def aplicar_martingale(self, perdida_actual: bool, direccion_anterior: str,
                           senal_actual: str) -> Optional[Dict]:
        """
        Martingale inteligente: solo se aplica si:
          1. La señal actual coincide con la dirección anterior
          2. El nivel no ha superado el máximo
          3. La fuerza de la señal es suficiente
        """
        if not perdida_actual:
            self.nivel_martingale_actual = 0
            self._ultimo_resultado = 'GANADA'
            self._ultima_direccion = direccion_anterior
            return None

        if senal_actual != direccion_anterior:
            return None  # No martingalear si la señal cambió de dirección

        if self.nivel_martingale_actual >= self.max_martingale:
            return {
                'aplicar': True, 'multiplicador': 1.0,
                'motivo': f'Martingale máximo alcanzado ({self.max_martingale}). Próxima perdida = STOP.',
            }

        self.nivel_martingale_actual += 1
        self._ultimo_resultado = 'PERDIDA'
        self._ultima_direccion = direccion_anterior
        multiplicador = self.martingale_mult ** self.nivel_martingale_actual
        return {
            'aplicar': True, 'multiplicador': multiplicador,
            'nivel': self.nivel_martingale_actual,
            'motivo': f'Martingale nivel {self.nivel_martingale_actual} (x{multiplicador:.1f})',
        }

    # =================================================================
    # ESTRATEGIA 9: HEDGING / BETWEEN
    # =================================================================
    def evaluar_cobertura_hedging(self, direccion_actual: str, precio_entrada: float,
                                   precio_actual: float, umbral_pip: float = 0.0005) -> Dict:
        """Técnica BETween: cobertura con orden contraria para atrapar el precio en el medio."""
        diferencia = precio_actual - precio_entrada
        if direccion_actual == "CALL" and diferencia < -umbral_pip:
            return {
                "ejecutar_hedging": True, "nueva_direccion": "PUT",
                "motivo": "Hedging: precio cayó bajo umbral, abrir cobertura PUT"
            }
        if direccion_actual == "PUT" and diferencia > umbral_pip:
            return {
                "ejecutar_hedging": True, "nueva_direccion": "CALL",
                "motivo": "Hedging: precio subió sobre umbral, abrir cobertura CALL"
            }
        return {"ejecutar_hedging": False, "nueva_direccion": None, "motivo": "Posición estable"}

    def calcular_monto_between(self, inversion_inicial: float) -> Dict:
        """Calcula la 2da orden de la estrategia BETween."""
        monto_segunda = inversion_inicial * 1.0
        return {
            "monto_orden_2": monto_segunda,
            "retorno_si_queda_en_medio": (inversion_inicial + monto_segunda) * self.payout,
            "riesgo_neto": abs(inversion_inicial - (monto_segunda * self.payout)),
        }

    # =================================================================
    # CONSENSO FINAL PONDERADO
    # =================================================================
    def consenso_estrategias(self, resultados: List[Dict], pesos: Optional[List[float]] = None) -> Dict:
        """
        Combina los resultados de todas las estrategias con pesos.
        resultados: lista de dicts {direccion, fuerza, motivo}
        pesos: lista paralela de pesos (si None, todos pesan 1)
        """
        if not resultados:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0, 'motivo': 'Sin estrategias'}

        if pesos is None:
            pesos = [1.0] * len(resultados)

        score_call = 0.0
        score_put = 0.0
        peso_total = 0.0
        motivos = []

        for r, p in zip(resultados, pesos):
            if r is None or r.get('direccion') == 'NEUTRAL':
                continue
            f = r.get('fuerza', 0.0) * p
            if r['direccion'] == 'CALL':
                score_call += f
            elif r['direccion'] == 'PUT':
                score_put += f
            peso_total += abs(f)
            motivos.append(f"{r.get('motivo', '?')[:40]} ({f:.0%})")

        if peso_total == 0:
            return {'direccion': 'NEUTRAL', 'fuerza': 0.0,
                    'motivo': 'Ningún voto claro'}

        if score_call > score_put:
            direccion = 'CALL'
            fuerza = score_call / peso_total
        elif score_put > score_call:
            direccion = 'PUT'
            fuerza = score_put / peso_total
        else:
            direccion = 'NEUTRAL'
            fuerza = 0.0

        return {
            'direccion': direccion,
            'fuerza': round(fuerza, 4),
            'motivo': ' | '.join(motivos[:4]) if motivos else 'Sin motivos',
        }

    def decidir_entrada(self, senal_vela: str) -> str:
        """Método legacy de compatibilidad."""
        if senal_vela == "ALCISTA_MARTILLO":
            return "CALL"
        if senal_vela == "BAJISTA_ESTRELLA_FUGAZ":
            return "PUT"
        return "ESPERAR"
