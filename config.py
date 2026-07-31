# config.py
# Parámetros globales de configuración del sistema
# IQ Option Pro Bot v3.0 - Deep Neural Edition

# --- CONFIGURACIÓN DE INTERFAZ ---
TITULO_VENTANA = "IQ Option Pro Bot v3.0 - Deep Neural Edition"
DIMENSIONES_VENTANA = "1300x820"

# Paleta de Colores (Deep Charcoal Glass - Platinum Edition)
COLOR_FONDO_PRINCIPAL = "#0d0f12"
COLOR_PANEL_OSCURO = "#15181f"
COLOR_BORDE = "#2a2e39"
COLOR_VERDE_NEON = "#00e676"
COLOR_VERDE_BOTON = "#00c853"
COLOR_ROJO_ALERTA = "#d50000"
COLOR_ROJO_BOTON = "#ff5252"
COLOR_AZUL_IA = "#3b82f6"
COLOR_VIOLETA_IA = "#8b5cf6"
COLOR_DORADO = "#f59e0b"
COLOR_TEXTO_MUTED = "#8a8d93"

# --- PARÁMETROS DE TRADING DEFAULT ---
PAIS_BROKER = "IQ Option"
CUENTA_DEFAULT = "PRACTICE"
MONTO_ENTRADA_DEFAULT = 2.00
PROFIT_MINIMO_DEFAULT = 0.80  # 80%

# --- PARÁMETROS DE RIESGO DEFAULT ---
MAX_RIESGO_OPERACION = 0.02   # 2% por entrada
MAX_PERDIDA_DIARIA = 0.10     # Stop Loss diario: 10%
META_GANANCIA_DIARIA = 0.15   # Take Profit diario: 15%
MAX_MARTINGALE_NIVELES = 3    # máximo 3 niveles de Martingale
MARTINGALE_MULTIPLICADOR = 2.2  # factor de multiplicación conservador

# --- PARÁMETROS DE ANÁLISIS ---
TIMEFRAMES_MULTI = [60, 120, 300, 900]  # 1M, 2M, 5M, 15M (multi-timeframe)
VENTANAS_VELAS = 100  # cuántas velas leer por timeframe
UMBRAL_CONFIANZA_NN = 0.65  # confianza mínima de la red neuronal para operar
UMBRAL_PATRONES_MINIMO = 0.55  # confianza mínima de patrón de velas

# --- ACTIVOS SOPORTADOS (IQ Option + OTC) ---
ACTIVOS_DISPONIBLES = [
    "EURUSD", "EURUSD-OTC",
    "GBPUSD", "GBPUSD-OTC",
    "USDJPY", "USDJPY-OTC",
    "AUDCAD", "AUDCAD-OTC",
    "NZDUSD", "NZDUSD-OTC",
    "EURJPY", "EURJPY-OTC",
    "GBPJPY", "GBPJPY-OTC",
    "AUDUSD", "AUDUSD-OTC",
    "USDCAD", "USDCAD-OTC",
    "USDCHF", "USDCHF-OTC",
    "BTCUSD", "BTCUSD-OTC",
    "ETHUSD", "ETHUSD-OTC",
]

# --- ESTRATEGIAS ACTIVAS (True = habilitada) ---
USAR_MULTI_TIMEFRAME = True
USAR_PATRONES_VELAS = True
USAR_NEURONAS_PROFUNDAS = True
USAR_MARTINGALE_INTELIGENTE = True
USAR_FIBONACCI = True
USAR_SOPORTES_RESISTENCIAS = True
USAR_MEMORIA_GANADAS = True  # usar memoria de operaciones ganadas
USAR_DIVERGENCIA_RSI = True
USAR_CRUCE_EMAS = True
USAR_BANDAS_BOLLINGER = True
