# motor_analisis_avanzado.py
# Motor de análisis avanzado con RED NEURONAL PROFUNDA + Multi-Timeframe + Memoria
#
# Combina:
#   * DeepTradingNet (5 capas densas + BatchNorm + Dropout)
#   * DetectorVelasPro (60+ patrones de velas)
#   * Indicadores técnicos completos (15+)
#   * Análisis multi-timeframe (1M, 2M, 5M, 15M)
#   * Memoria de operaciones ganadas (refuerzo por similitud)
#   * Retrocesos de Fibonacci
#   * Soportes y resistencias
#   * Conteo de ondas de Elliot simplificado

import numpy as np
import pandas as pd
import torch
from typing import Dict, List, Optional

from indicadores import calcular_todos_los_indicadores
from patrones_velas import DetectorVelasPro
from redes_neuronales.modelo_neuronal import DeepTradingNet


class NeuralAnalysisEngine:
    """
    Motor de análisis con red neuronal profunda para predicción de dirección.
    Salidas:
        signal: 'COMPRA' | 'VENTA' | 'NEUTRAL'
        prob_compra: float (0-1)
        prob_venta: float (0-1)
        prob_neutral: float (0-1)
        confianza_nn: float (0-1) - la confianza reportada por la red
        patrones_detectados: list
        soportes_resistencias: dict
        memory_boost: float - ajuste de la predicción por memoria de ganadas
        analisis_completo: dict - todo el detalle
    """

    # Features de indicadores (debe coincidir con el orden en construir_features)
    INDICADOR_FEATURES = [
        'dist_ema_9', 'dist_ema_21', 'dist_ema_50', 'dist_ema_100', 'dist_ema_200',
        'rsi', 'rsi_7', 'rsi_21',
        'macd_hist_norm',
        'bollinger_pct', 'bollinger_width',
        'atr', 'atr_7',
        'stoch_k', 'stoch_d',
        'adx',
        'williams_r',
        'cci',
        'momentum_10', 'roc_12',
        'fib_38.2', 'fib_50.0', 'fib_61.8', 'fib_100.0',
        'obv_norm', 'dist_vwap',
        'divergencia_rsi',
    ]

    def __init__(self, input_features_dim: int = 60, use_gpu: bool = False):
        self.input_dim = input_features_dim
        self.device = torch.device('cuda' if use_gpu and torch.cuda.is_available() else 'cpu')
        self.detector_velas = DetectorVelasPro()

        # Inicializar red neuronal profunda
        self.modelo = DeepTradingNet(input_dim=input_features_dim).to(self.device)
        self.modelo.eval()

        # Memoria de operaciones (cargada externamente)
        self.memoria_ganadas: List[Dict] = []
        self.umbral_similitud_memoria = 0.80

        # Pesos por categoría de features (ajustables)
        self.peso_patrones = 0.40
        self.peso_indicadores = 0.30
        self.peso_memoria = 0.15
        self.peso_multiframe = 0.15

    # ----------------------------------------------------------------
    # CONSTRUCCIÓN DEL VECTOR DE FEATURES
    # ----------------------------------------------------------------
    def construir_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Construye el vector de features para la red neuronal.
        Combina: indicadores técnicos + one-hot de patrones detectados.
        """
        if df is None or len(df) < 5:
            return np.zeros(self.input_dim, dtype=np.float32)

        # Calcular indicadores si no están
        if 'rsi' not in df.columns:
            df = calcular_todos_los_indicadores(df)

        # Tomar última fila de features
        ultima = df.iloc[-1]

        features_indicadores = []
        for col in self.INDICADOR_FEATURES:
            if col in df.columns:
                v = float(ultima[col])
                # Clip a rangos razonables
                v = np.clip(v, -5.0, 5.0)
                features_indicadores.append(v)
            else:
                features_indicadores.append(0.0)

        # Análisis de patrones en la última vela
        analisis = self.detector_velas.analizar_velas(df.tail(5))

        # One-hot simplificado de presencia de patrones
        # 25 patrones clave como features binarios
        patrones_clave_alcistas = [
            "Martillo (Hammer)", "Envolvente Alcista (Bullish Engulfing)",
            "Estrella de la Mañana (Morning Star)", "Tres Soldados Blancos",
            "Libélula Doji (Dragonfly)", "Gran Vela Blanca (Big White)",
            "Larga Sombra Inferior", "Marubozu Blanco",
            "Línea Perforante (Piercing Line)", "Bebé Abandonado Alcista",
            "Kicking Alcista", "Estrella Mañana Doji", "Tres Métodos Alcista (Rising)",
        ]
        patrones_clave_bajistas = [
            "Estrella Fugaz (Shooting Star)", "Envolvente Bajista (Bearish Engulfing)",
            "Estrella del Atardecer (Evening Star)", "Tres Cuervos Negros",
            "Hombre Colgado (Hanging Man)", "Lápida Doji (Gravestone)",
            "Gran Vela Negra (Big Black)", "Larga Sombra Superior",
            "Marubozu Negro", "Cubierta Nube Oscura (Dark Cloud)",
            "Bebé Abandonado Bajista", "Kicking Bajista",
            "Estrella Atardecer Doji",
        ]

        for p in patrones_clave_alcistas:
            detectado = any(n == p for n, _ in analisis['patrones_alcistas'])
            features_indicadores.append(1.0 if detectado else 0.0)

        for p in patrones_clave_bajistas:
            detectado = any(n == p for n, _ in analisis['patrones_bajistas'])
            features_indicadores.append(1.0 if detectado else 0.0)

        # Features extra de momentum y consenso
        features_indicadores.append(analisis['score_alcista'])
        features_indicadores.append(analisis['score_bajista'])
        features_indicadores.append(analisis['fuerza_total'])
        features_indicadores.append(1.0 if analisis['tendencia'] > 0 else (-1.0 if analisis['tendencia'] < 0 else 0.0))

        # Ajustar tamaño al input_dim esperado (rellenar o truncar)
        if len(features_indicadores) < self.input_dim:
            features_indicadores += [0.0] * (self.input_dim - len(features_indicadores))
        else:
            features_indicadores = features_indicadores[:self.input_dim]

        return np.array(features_indicadores, dtype=np.float32)

    # ----------------------------------------------------------------
    # INFERENCIA DE LA RED
    # ----------------------------------------------------------------
    def predecir_direccion(self, features: np.ndarray) -> Dict:
        """
        Pasa el vector de features por la red neuronal profunda.
        Retorna: logits, probabilidades, confianza estimada.
        """
        with torch.no_grad():
            x = torch.FloatTensor(features).unsqueeze(0).to(self.device)
            logits, confianza = self.modelo(x)
            probs = torch.softmax(logits, dim=1).cpu().numpy()[0]

        return {
            'logits': logits.cpu().numpy()[0],
            'probabilidades': probs,
            'prob_call': float(probs[0]),
            'prob_put': float(probs[1]),
            'prob_neutral': float(probs[2]),
            'confianza_nn': float(confianza.cpu().numpy()[0][0]),
            'prediccion_nn_idx': int(np.argmax(probs)),
        }

    # ----------------------------------------------------------------
    # MEMORIA: cargar ejemplos ganadores para reforzar predicción
    # ----------------------------------------------------------------
    def cargar_memoria(self, ejemplos_ganados: List[Dict]):
        """Carga ejemplos de operaciones ganadas para usar como referencia."""
        self.memoria_ganadas = ejemplos_ganados
        return len(ejemplos_ganados)

    def similitud_con_memoria(self, features: np.ndarray) -> float:
        """
        Calcula un score de similitud con operaciones pasadas ganadas.
        Devuelve un valor entre -1 y 1:
           > 0 → el patrón actual se parece a ganadas CALL
           < 0 → se parece a ganadas PUT
        """
        if not self.memoria_ganadas:
            return 0.0

        # Cada ejemplo en memoria tiene 'features', 'direccion'
        score_call = 0.0
        score_put = 0.0
        n_call = 0
        n_put = 0

        for ej in self.memoria_ganadas[-200:]:  # últimas 200
            ej_features = ej.get('features', None)
            ej_dir = ej.get('direccion', '')
            if ej_features is None:
                continue
            # Cosine similarity
            min_len = min(len(features), len(ej_features))
            a = features[:min_len]
            b = ej_features[:min_len]
            norm_a = np.linalg.norm(a) + 1e-8
            norm_b = np.linalg.norm(b) + 1e-8
            sim = float(np.dot(a, b) / (norm_a * norm_b))

            if ej_dir == 'CALL':
                score_call += sim
                n_call += 1
            elif ej_dir == 'PUT':
                score_put += sim
                n_put += 1

        avg_call = score_call / max(n_call, 1)
        avg_put = score_put / max(n_put, 1)
        return float(avg_call - avg_put)

    # ----------------------------------------------------------------
    # ANÁLISIS MULTI-TIMEFRAME
    # ----------------------------------------------------------------
    def analizar_multitimeframe(self, broker, simbolo: str, timeframes: List[int]) -> Dict:
        """
        Analiza el activo en múltiples timeframes.
        Retorna un consenso ponderado.
        """
        resultados = {}
        for tf in timeframes:
            try:
                velas = broker.obtener_velas_recientes(simbolo, tf, 50)
                if velas and len(velas) >= 5:
                    df = pd.DataFrame(velas)
                    df = calcular_todos_los_indicadores(df)
                    features = self.construir_features(df)
                    pred = self.predecir_direccion(features)
                    resultados[tf] = {
                        'prob_call': pred['prob_call'],
                        'prob_put': pred['prob_put'],
                        'prob_neutral': pred['prob_neutral'],
                        'confianza': pred['confianza_nn'],
                    }
            except Exception as e:
                resultados[tf] = {'error': str(e)}

        if not resultados:
            return {'consenso': 'NEUTRAL', 'fuerza': 0.0, 'por_tf': {}}

        # Consenso: timeframes más largos pesan más
        score_call = 0.0
        score_put = 0.0
        peso_total = 0.0

        for tf, r in resultados.items():
            if 'error' in r:
                continue
            peso = np.log2(tf / 60 + 1) + 1  # TF más largo pesa más
            score_call += r['prob_call'] * peso
            score_put += r['prob_put'] * peso
            peso_total += peso

        if peso_total == 0:
            return {'consenso': 'NEUTRAL', 'fuerza': 0.0, 'por_tf': resultados}

        score_call /= peso_total
        score_put /= peso_total

        if score_call > score_put * 1.05:
            consenso = 'CALL'
            fuerza = score_call
        elif score_put > score_call * 1.05:
            consenso = 'PUT'
            fuerza = score_put
        else:
            consenso = 'NEUTRAL'
            fuerza = 0.0

        return {
            'consenso': consenso,
            'fuerza': float(fuerza),
            'por_tf': resultados,
        }

    # ----------------------------------------------------------------
    # ANÁLISIS COMPLETO (punto de entrada principal)
    # ----------------------------------------------------------------
    def analyze(self, df: pd.DataFrame, simbolo: str = '', broker=None,
                usar_multitimeframe: bool = True, timeframes: List[int] = None) -> Dict:
        """
        Análisis completo de un DataFrame de velas.
        Retorna la señal final con probabilidades, confianza, patrones, etc.
        """
        if df is None or len(df) < 5:
            return self._resultado_vacio()

        # 1. Indicadores
        if 'rsi' not in df.columns:
            df = calcular_todos_los_indicadores(df)

        # 2. Features para la red
        features = self.construir_features(df)

        # 3. Predicción de la red neuronal
        pred_nn = self.predecir_direccion(features)

        # 4. Análisis de patrones de velas
        analisis_patrones = self.detector_velas.analizar_velas(df.tail(10))

        # 5. Multi-timeframe
        analisis_mtf = {'consenso': 'NEUTRAL', 'fuerza': 0.0, 'por_tf': {}}
        if usar_multitimeframe and broker is not None and simbolo:
            tfs = timeframes or [60, 120, 300, 900]
            try:
                analisis_mtf = self.analizar_multitimeframe(broker, simbolo, tfs)
            except Exception as e:
                analisis_mtf = {'consenso': 'NEUTRAL', 'fuerza': 0.0, 'error': str(e), 'por_tf': {}}

        # 6. Memoria (boost por similitud con ganadas)
        mem_boost = self.similitud_con_memoria(features)

        # 7. Consenso ponderado final
        prob_call = (
            pred_nn['prob_call'] * self.peso_indicadores +
            (analisis_patrones['score_alcista'] / max(
                analisis_patrones['score_alcista'] + analisis_patrones['score_bajista'], 1
            )) * self.peso_patrones +
            (1.0 if analisis_mtf.get('consenso') == 'CALL' else 0.0) * self.peso_multiframe +
            max(mem_boost, 0) * self.peso_memoria
        )
        prob_put = (
            pred_nn['prob_put'] * self.peso_indicadores +
            (analisis_patrones['score_bajista'] / max(
                analisis_patrones['score_alcista'] + analisis_patrones['score_bajista'], 1
            )) * self.peso_patrones +
            (1.0 if analisis_mtf.get('consenso') == 'PUT' else 0.0) * self.peso_multiframe +
            max(-mem_boost, 0) * self.peso_memoria
        )

        # Ajuste por divergencia RSI
        if 'divergencia_rsi' in df.columns:
            div = float(df['divergencia_rsi'].iloc[-1])
            if div > 0:
                prob_call += 0.05
                prob_put -= 0.02
            elif div < 0:
                prob_put += 0.05
                prob_call -= 0.02

        # Normalizar
        total = prob_call + prob_put
        if total > 0:
            prob_call = max(0, min(1, prob_call / total))
            prob_put = max(0, min(1, prob_put / total))
        prob_neutral = max(0, 1 - prob_call - prob_put)

        # Decisión final
        if prob_call > 0.50 and prob_call > prob_put:
            signal = 'COMPRA'
        elif prob_put > 0.50 and prob_put > prob_call:
            signal = 'VENTA'
        else:
            signal = 'NEUTRAL'

        return {
            'signal': signal,
            'prob_compra': round(prob_call, 4),
            'prob_venta': round(prob_put, 4),
            'prob_neutral': round(prob_neutral, 4),
            'confianza_nn': round(pred_nn['confianza_nn'], 4),
            'ram_similarity_score': round(mem_boost, 4),
            'patrones_alcistas': analisis_patrones['patrones_alcistas'],
            'patrones_bajistas': analisis_patrones['patrones_bajistas'],
            'patrones_neutrales': analisis_patrones['patrones_neutrales'],
            'direccion_patrones': analisis_patrones['direccion_consenso'],
            'tendencia': analisis_patrones['tendencia'],
            'soportes': analisis_patrones['soportes'],
            'resistencias': analisis_patrones['resistencias'],
            'patron_chartista': analisis_patrones['patron_chartista'],
            'multitimeframe': analisis_mtf,
            'features': features,
        }

    def _resultado_vacio(self) -> Dict:
        return {
            'signal': 'NEUTRAL',
            'prob_compra': 0.0, 'prob_venta': 0.0, 'prob_neutral': 1.0,
            'confianza_nn': 0.0, 'ram_similarity_score': 0.0,
            'patrones_alcistas': [], 'patrones_bajistas': [], 'patrones_neutrales': [],
            'direccion_patrones': 'NEUTRAL', 'tendencia': 0,
            'soportes': [], 'resistencias': [], 'patron_chartista': None,
            'multiframe': {'consenso': 'NEUTRAL', 'fuerza': 0.0, 'por_tf': {}},
            'features': None,
        }
