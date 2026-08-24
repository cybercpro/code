#!/usr/bin/env python3
import webbrowser
import os
import sys

def limpiar_pantalla():
    """Limpia la consola dependiendo del sistema operativo."""
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_menu():
    """Muestra las opciones disponibles."""
    print("=" * 40)
    print("       🌐 MENÚ DE NAVEGACIÓN RÁPIDA 🌐")
    print("=" * 40)
    print("1. Google")
    print("2. YouTube")
    print("3. GitHub")
    print("4. Stack Overflow")
    print("5. Wikipedia")
    print("6. Twitter (X)")
    print("7. Salir")
    print("=" * 40)

def abrir_pagina(url):
    """Abre la URL en el navegador predeterminado."""
    print(f"\n🚀 Abriendo página...")
    webbrowser.open(url)

def main():
    # Diccionario con las URLs
    sitios = {
        '1': 'https://www.google.com',
        '2': 'https://www.youtube.com',
        '3': 'https://www.github.com',
        '4': 'https://stackoverflow.com',
        '5': 'https://es.wikipedia.org',
        '6': 'https://twitter.com'
    }

    while True:
        mostrar_menu()
        opcion = input("\nSelecciona una opción (1-7): ").strip()

        if opcion == '7':
            print("\n👋 ¡Hasta luego! Que tengas un gran día.")
            break
        
        if opcion in sitios:
            abrir_pagina(sitios[opcion])
            input("\nPresiona [ENTER] para volver al menú...")
            limpiar_pantalla()
        else:
            print("\n❌ Opción no válida. Por favor intenta de nuevo.")
            input("Presiona [ENTER] para continuar...")
            limpiar_pantalla()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Programa interrumpido por el usuario.")
        sys.exit(0)
