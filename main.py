# main.py
# Punto de entrada principal del IQ Option Pro Bot v3.0
# Inicializa la GUI CustomTkinter y lanza el controlador.

import sys
from controlador import ControladorBot
from interfaz_pro import InterfazPro


def main():
    # 1. Inicializar la interfaz gráfica
    app = InterfazPro()

    # 2. Función callback para enviar logs a la GUI
    def logger_gui(mensaje: str):
        if hasattr(app, 'escribir_log'):
            app.escribir_log(mensaje)
        elif hasattr(app, 'log'):
            app.log(mensaje)
        elif hasattr(app, 'consola'):
            app.consola.insert("end", f"{mensaje}\n")
            app.consola.see("end")
        else:
            print(f"[LOG GUI]: {mensaje}")

    # 3. Inicializar el Controlador
    controlador = ControladorBot(gui_logger=logger_gui)
    app.controlador = controlador

    # 4. Bucle temporizado para vaciar la cola de mensajes
    def procesar_cola_mensajes():
        controlador.vaciar_cola_mensajes()
        app.after(100, procesar_cola_mensajes)

    app.after(100, procesar_cola_mensajes)

    # 5. Lanzar la aplicación
    print("=" * 60)
    print("  IQ Option Pro Bot v3.0 - Deep Neural Edition")
    print("  Red Neuronal Profunda + 60+ Patrones + Multi-Timeframe")
    print("  Memoria Persistente + 9 Estrategias Simultáneas")
    print("=" * 60)
    app.mainloop()


if __name__ == "__main__":
    main()
