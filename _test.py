# Test rápido de los módulos del bot
import sys
sys.path.insert(0, '.')

import os
os.chdir(r'C:\Users\ELGAMERO\Desktop\PythonProject5')

print("=== Test de imports ===")
import config
print("OK config")
import indicadores
print("OK indicadores")
import patrones_velas
print("OK patrones_velas")
import gestion_riesgo
print("OK gestion_riesgo")
import estrategias
print("OK estrategias")
from memoria.base_datos import MemoriaOperaciones
print("OK memoria.base_datos")
from conocimiento.base_conocimiento import BaseConocimiento
print("OK conocimiento")
from redes_neuronales.modelo_neuronal import DeepTradingNet
print("OK redes_neuronales.modelo_neuronal")
from motor_analisis_avanzado import NeuralAnalysisEngine
print("OK motor_analisis_avanzado")
from core_loop import TradingEngine
print("OK core_loop")
from controlador import ControladorBot
print("OK controlador")
from conexion_broker import ConexionBroker
print("OK conexion_broker")

print("\n=== Test de funcionalidad ===")

# Test del detector de patrones
from patrones_velas import DetectorVelasPro
import pandas as pd
import numpy as np

# Generar datos sintéticos
np.random.seed(42)
n = 100
df = pd.DataFrame({
    'open': np.cumsum(np.random.randn(n)) + 100,
    'high': np.zeros(n),
    'low': np.zeros(n),
    'close': np.zeros(n),
    'volume': np.random.rand(n) * 1000,
})
df['high'] = df['open'] + np.abs(np.random.randn(n)) * 0.5
df['low'] = df['open'] - np.abs(np.random.randn(n)) * 0.5
df['close'] = df['open'] + np.random.randn(n) * 0.3

detector = DetectorVelasPro()
resultado = detector.analizar_velas(df)
n_alc = len(resultado["patrones_alcistas"])
n_baj = len(resultado["patrones_bajistas"])
n_neu = len(resultado["patrones_neutrales"])
print(f"Patrones detectados: {n_alc} alcistas, {n_baj} bajistas, {n_neu} neutrales")
print(f"Tendencia: {resultado['tendencia']}, Chart: {resultado['patron_chartista']}")

# Test del motor de análisis
from motor_analisis_avanzado import NeuralAnalysisEngine
engine = NeuralAnalysisEngine(input_features_dim=60)
analisis = engine.analyze(df, simbolo='EURUSD', broker=None, usar_multitimeframe=False)
print(f"\nSeñal del motor: {analisis['signal']}")
print(f"Prob CALL: {analisis['prob_compra']:.2%}")
print(f"Prob PUT: {analisis['prob_venta']:.2%}")
print(f"Confianza NN: {analisis['confianza_nn']:.2%}")
if analisis['features'] is not None:
    print(f"Features shape: {analisis['features'].shape}")

# Test del gestor de riesgo
from gestion_riesgo import GestorRiesgo
gestor = GestorRiesgo(saldo_inicial=1000)
monto = gestor.calcular_monto_entrada(fuerza_senal=0.8)
print(f"\nMonto entrada: ${monto:.2f}")

# Test de memoria
from memoria.base_datos import MemoriaOperaciones
mem = MemoriaOperaciones(directorio_base='memoria')
stats = mem.obtener_estadisticas()
print(f"\nMemoria: {stats['total_ganadas']} ganadas, {stats['total_perdidas']} perdidas")

# Test de estrategias
from estrategias import EstrategiaOpciones
estrategia = EstrategiaOpciones()
r = estrategia.estrategia_patrones_velas(resultado["patrones_alcistas"], resultado["patrones_bajistas"])
print(f"\nEstrategia patrones: {r['direccion']} ({r['fuerza']:.2%})")
print(f"Motivo: {r['motivo'][:80]}")

# Test de conocimiento
from conocimiento.base_conocimiento import obtener_conocimiento
conocimiento = obtener_conocimiento()
resumen = conocimiento.obtener_seccion('elliot')
print(f"\nConocimiento cargado. Sección Elliot: {len(resumen)} caracteres")

# Test de red neuronal
import torch
net = DeepTradingNet(input_dim=60)
x = torch.randn(2, 60)
logits, conf = net(x)
print(f"\nRed neuronal: input {x.shape} -> logits {logits.shape}, confianza {conf.shape}")
print(f"Logits ejemplo: {logits[0].detach().numpy()}")

print("\n" + "=" * 60)
print("TODOS LOS TESTS PASARON EXITOSAMENTE")
print("=" * 60)
