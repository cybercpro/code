# redes_neuronales/cerebro_ai.py
# MANTENIDO SOLO COMO COMPATIBILIDAD.
# Toda la lógica neuronal ahora está en:
#   - redes_neuronales/modelo_neuronal.py  (definición de la red profunda)
#   - motor_analisis_avanzado.py            (motor que la usa con 60+ features)
# Este archivo queda como redirección para imports antiguos.

import warnings
warnings.warn(
    "redes_neuronales.cerebro_ai ha sido reemplazado por "
    "redes_neuronales.modelo_neuronal + motor_analisis_avanzado",
    DeprecationWarning,
    stacklevel=2,
)

# Re-exporta las clases nuevas para mantener compatibilidad
from .modelo_neuronal import DeepTradingNet, DeepTradingLSTM, ModeloHibrido  # noqa: F401
