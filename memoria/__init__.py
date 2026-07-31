"""
Sistema de memoria del bot.
Guarda ejemplos de operaciones ganadas y perdidas en archivos JSON,
los cuales son utilizados después por la red neuronal como referencia.
"""

from .base_datos import MemoriaOperaciones

__all__ = ['MemoriaOperaciones']
