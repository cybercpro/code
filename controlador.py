# controlador.py
# Controlador del Bot v3.0 con Red Neuronal Profunda.
# Lanza el motor de trading en un hilo separado y gestiona la cola
# de mensajes para actualizar la GUI en vivo.

import threading
import queue
from core_loop import TradingEngine


class ControladorBot:
    """
    Clase principal que controla la lógica del bot.
    Se comunica con la interfaz gráfica y gestiona el ciclo de vida
    del motor de trading.
    """

    def __init__(self, gui_logger=None):
        self.gui_logger = gui_logger
        self.cola_mensajes = queue.Queue()
        self.motor_trading = None
        self.hilo_trading = None
        self.ejecutando = False

        self.log("🧠 Inicializando Controlador del Bot v3.0 (Deep Neural Edition)...")
        self.log("✅ Cerebro neuronal cargado. Esperando conexión al bróker.")

    def log(self, mensaje):
        if self.gui_logger:
            self.gui_logger(mensaje)
        else:
            print(f"[CONTROLADOR] {mensaje}")

    def iniciar(self, credenciales, config):
        """
        Lanzado por la GUI al hacer clic en 'Iniciar Bot'.
        Inicia el motor de trading en un hilo daemon.
        """
        if self.ejecutando:
            self.log("⚠️ El bot ya está en ejecución. Deténlo primero.")
            return

        self.log(f"🔌 Conectando a IQ Option: {credenciales.get('email', 'N/A')}")
        self.log(f"⚙️ Config: activo={config.get('activo')} | TF={config.get('timeframe')}s")

        try:
            self.motor_trading = TradingEngine(credenciales, config, self.cola_mensajes)
            self.ejecutando = True
            self.hilo_trading = threading.Thread(
                target=self.motor_trading.ejecutar_bucle_principal,
                daemon=True,
            )
            self.hilo_trading.start()
            self.log("🚀 Motor de trading iniciado en segundo plano")
            self.log("🧠 Red Neuronal Profunda activa (5 capas, 60+ features)")
            self.log("⏱ Análisis multi-timeframe: 1M / 2M / 5M / 15M")
            self.log("📚 Memoria persistente: operaciones ganadas cargadas")
        except Exception as e:
            self.log(f"❌ Error al iniciar el motor de trading: {e}")
            import traceback
            self.log(traceback.format_exc())
            self.ejecutando = False

    def detener(self):
        """Solicita la detención segura del motor de trading."""
        self.log("🛑 Solicitando detención del motor de trading...")
        if self.motor_trading:
            self.motor_trading.detener()
        self.ejecutando = False
        if self.hilo_trading and self.hilo_trading.is_alive():
            self.hilo_trading.join(timeout=5)
        self.log("✅ Motor de trading detenido correctamente")

    def vaciar_cola_mensajes(self):
        """
        Llamado periódicamente por la GUI (cada 100ms).
        Vacía la cola de mensajes y los envía a la GUI.
        """
        try:
            while not self.cola_mensajes.empty():
                mensaje = self.cola_mensajes.get_nowait()
                if self.gui_logger:
                    self.gui_logger(mensaje)
        except queue.Empty:
            pass
        except Exception as e:
            if self.gui_logger:
                self.gui_logger(f"[ERROR COLA] {e}")

    def obtener_estadisticas(self):
        """Retorna estadísticas del motor si está activo."""
        if not self.motor_trading:
            return None
        return {
            'ganadas': self.motor_trading.operaciones_ganadas,
            'perdidas': self.motor_trading.operaciones_perdidas,
            'total': self.motor_trading.operaciones_ganadas + self.motor_trading.operaciones_perdidas,
        }
