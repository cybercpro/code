# memoria/base_datos.py
# Sistema de memoria persistente para el bot.
# Guarda cada operación (ganada o perdida) en archivos JSON con:
#   - timestamp, activo, dirección, monto, payout, profit
#   - features de la red en el momento de la decisión
#   - indicadores clave
#   - patrones detectados
#   - estado de la cuenta
#
# Estructura de carpetas:
#   memoria/
#       ganadas/*.json
#       perdidas/*.json
#       indice.json  (resumen rápido)

import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional


class MemoriaOperaciones:
    """
    Gestor de la memoria de operaciones. Aprende de las ganadas
    y evita repetir las perdidas.
    """

    def __init__(self, directorio_base: str = "memoria"):
        self.directorio_base = directorio_base
        self.dir_ganadas = os.path.join(directorio_base, "ganadas")
        self.dir_perdidas = os.path.join(directorio_base, "perdidas")
        self.archivo_indice = os.path.join(directorio_base, "indice.json")

        # Crear carpetas
        os.makedirs(self.dir_ganadas, exist_ok=True)
        os.makedirs(self.dir_perdidas, exist_ok=True)

        # Cargar índice
        self.indice = self._cargar_indice()

    def _cargar_indice(self) -> Dict:
        if os.path.exists(self.archivo_indice):
            try:
                with open(self.archivo_indice, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "total_ganadas": 0,
            "total_perdidas": 0,
            "ultima_actualizacion": None,
            "por_activo": {},
        }

    def _guardar_indice(self):
        try:
            with open(self.archivo_indice, "w", encoding="utf-8") as f:
                json.dump(self.indice, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[MEMORIA] Error al guardar índice: {e}")

    # ----------------------------------------------------------------
    # REGISTRO DE OPERACIONES
    # ----------------------------------------------------------------
    def registrar_operacion(
        self,
        direccion: str,           # 'CALL' o 'PUT'
        activo: str,
        monto: float,
        payout: float,
        profit: float,            # positivo si ganó
        exito: bool,
        features: Optional[List[float]] = None,
        indicadores: Optional[Dict] = None,
        patrones: Optional[List[str]] = None,
        timeframe: int = 60,
        estrategia: str = "default",
        notas: str = "",
    ) -> str:
        """
        Registra una operación (ganada o perdida) en el archivo correspondiente.
        Retorna el ID del registro.
        """
        op_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        registro = {
            "id": op_id,
            "timestamp": datetime.now().isoformat(),
            "direccion": direccion,
            "activo": activo,
            "monto": round(monto, 2),
            "payout": round(payout, 4),
            "profit": round(profit, 2),
            "exito": exito,
            "timeframe": timeframe,
            "estrategia": estrategia,
            "notas": notas,
            "features": features if features is not None else [],
            "indicadores": indicadores or {},
            "patrones": patrones or [],
        }

        carpeta = self.dir_ganadas if exito else self.dir_perdidas
        ruta = os.path.join(carpeta, f"{op_id}.json")
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump(registro, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[MEMORIA] Error al guardar operación: {e}")
            return None

        # Actualizar índice
        if exito:
            self.indice["total_ganadas"] += 1
        else:
            self.indice["total_perdidas"] += 1
        self.indice["ultima_actualizacion"] = datetime.now().isoformat()
        if activo not in self.indice["por_activo"]:
            self.indice["por_activo"][activo] = {"ganadas": 0, "perdidas": 0}
        if exito:
            self.indice["por_activo"][activo]["ganadas"] += 1
        else:
            self.indice["por_activo"][activo]["perdidas"] += 1
        self._guardar_indice()

        return op_id

    # ----------------------------------------------------------------
    # CARGA DE MEMORIA
    # ----------------------------------------------------------------
    def cargar_ejemplos_ganados(self, max_ejemplos: int = 500, solo_activo: str = None) -> List[Dict]:
        """
        Carga ejemplos de operaciones ganadas desde disco.
        Si solo_activo se especifica, filtra por ese activo.
        Retorna la lista de registros (los más recientes primero).
        """
        ejemplos = []
        try:
            archivos = sorted(os.listdir(self.dir_ganadas), reverse=True)
            for archivo in archivos[:max_ejemplos * 2]:
                if not archivo.endswith(".json"):
                    continue
                ruta = os.path.join(self.dir_ganadas, archivo)
                try:
                    with open(ruta, "r", encoding="utf-8") as f:
                        reg = json.load(f)
                    if solo_activo and reg.get("activo") != solo_activo:
                        continue
                    ejemplos.append(reg)
                    if len(ejemplos) >= max_ejemplos:
                        break
                except Exception:
                    continue
        except Exception as e:
            print(f"[MEMORIA] Error al cargar ejemplos: {e}")
        return ejemplos

    def cargar_ejemplos_perdidos(self, max_ejemplos: int = 500, solo_activo: str = None) -> List[Dict]:
        """Carga ejemplos de operaciones perdidas (para evitar repetirlas)."""
        ejemplos = []
        try:
            archivos = sorted(os.listdir(self.dir_perdidas), reverse=True)
            for archivo in archivos[:max_ejemplos * 2]:
                if not archivo.endswith(".json"):
                    continue
                ruta = os.path.join(self.dir_perdidas, archivo)
                try:
                    with open(ruta, "r", encoding="utf-8") as f:
                        reg = json.load(f)
                    if solo_activo and reg.get("activo") != solo_activo:
                        continue
                    ejemplos.append(reg)
                    if len(ejemplos) >= max_ejemplos:
                        break
                except Exception:
                    continue
        except Exception as e:
            print(f"[MEMORIA] Error al cargar perdidos: {e}")
        return ejemplos

    # ----------------------------------------------------------------
    # ESTADÍSTICAS
    # ----------------------------------------------------------------
    def obtener_estadisticas(self) -> Dict:
        """Retorna un resumen de la memoria almacenada."""
        return {
            "total_ganadas": self.indice.get("total_ganadas", 0),
            "total_perdidas": self.indice.get("total_perdidas", 0),
            "win_rate": (
                self.indice["total_ganadas"] /
                max(self.indice["total_ganadas"] + self.indice["total_perdidas"], 1)
            ),
            "ultima_actualizacion": self.indice.get("ultima_actualizacion"),
            "por_activo": self.indice.get("por_activo", {}),
        }

    def limpiar_memoria(self, mantener_ultimas: int = 1000):
        """Limpia la memoria dejando solo las N operaciones más recientes."""
        for carpeta in [self.dir_ganadas, self.dir_perdidas]:
            try:
                archivos = sorted(os.listdir(carpeta), reverse=True)
                for archivo in archivos[mantener_ultimas:]:
                    os.remove(os.path.join(carpeta, archivo))
            except Exception as e:
                print(f"[MEMORIA] Error limpiando: {e}")
