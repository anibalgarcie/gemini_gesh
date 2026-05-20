import os
from estructuras import ListaDoble, ListaSimpleLog
from modelos import Chatbot, guardar_datos, cargar_datos
# Driver Program: Orquestador del sistema basado en el patrón de diseño de comandos (Módulo 6)
# Inicialización del sistema
coleccion_bots = ListaDoble()
registro_errores = ListaSimpleLog() 
bot_actual = None

# Leer ruta desde config.ini
RUTA_ARCHIVO = "datos.json" # Por defecto
try:
    with open("config.ini", "r") as f:
        for linea in f:
            if "RUTA_DATOS" in linea:
                RUTA_ARCHIVO = linea.split("=")[1].strip().replace('"', '')
except FileNotFoundError:
    pass

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_menu_principal():
    print("\n" + "="*30)
    print("   GEMINI MESH SYSTEM")
    print("="*30)
    print(f"Bot activo: {bot_actual.nombre if bot_actual else 'Ninguno'}")
    print("-"*30)
    print("Comandos disponibles:")
    print("  /list           - Ver todos los perfiles")
    print("  /select [ID]    - Seleccionar un chatbot")
    print("  /create         - Crear nuevo perfil")
    print("  /delete [ID]    - Eliminar un perfil")
    print("  /chat [msg]     - Enviar mensaje al bot")
    print("  /undo           - Restaurar config. previa")
    print("  /current        - Ver contexto (Cola)")
    print("  /logs           - Ver registro de errores")        
    print("  /exit           - Salir y guardar")
    print("="*30)

def ejecutar():
    global bot_actual
    cargar_datos(coleccion_bots, RUTA_ARCHIVO)
    
    # Seleccionar el primero por defecto si existe
    if coleccion_bots.cabeza:
        bot_actual = coleccion_bots.cabeza.dato
    # Bucle principal de la interfaz CLI con validaciones de entrada de usuario
    while True:
        mostrar_menu_principal()
        entrada = input("\n> ").strip().split(" ", 1)
        comando = entrada[0].lower()
        args = entrada[1] if len(entrada) > 1 else ""
        
        try:
            if comando == "/exit":
                guardar_datos(coleccion_bots, RUTA_ARCHIVO)
                print("Datos guardados. ¡Adiós!")
                break

            elif comando == "/list":
                print("\n--- LISTA DE PERFILES ---")
                actual = coleccion_bots.cabeza
                while actual:
                    print(f"ID: {actual.dato.id} | Nombre: {actual.dato.nombre} | Modelo: {actual.dato.modelo}")
                    actual = actual.siguiente

            elif comando == "/create":
                # Validaciones de datos (Pauta 7)
                nombre = input("Nombre del bot: ")
                modelo = input("Modelo (ej. gemini-1.5-flash): ")
                api_key = input("API Key: ")
                instr = input("Instrucciones de sistema: ")
                
                # Generar ID simple (basado en el último ID + 1)
                nuevo_id = 1
                if coleccion_bots.cola:
                    nuevo_id = coleccion_bots.cola.dato.id + 1
                
                nuevo_bot = Chatbot(nuevo_id, nombre, modelo, api_key, instr)
                coleccion_bots.insertar_final(nuevo_bot)
                print(f"\n¡Bot '{nombre}' creado con éxito!")
            elif comando == "/delete":
                if not args:
                    print("Error: Indica el ID. Ejemplo: /delete 1")
                    continue
                target_id = int(args)
                if coleccion_bots.eliminar(target_id):
                    print(f"Bot con ID {target_id} eliminado exitosamente.")
                    # Si borramos el bot que estábamos usando, lo deseleccionamos
                    if bot_actual and bot_actual.id == target_id:
                        bot_actual = None 
                else:
                    print("Error: ID no encontrado.")
            elif comando == "/select":
                if not args:
                    print("Error: Indica el ID. Ejemplo: /select 1")
                    continue
                target_id = int(args)
                actual = coleccion_bots.cabeza
                encontrado = False
                while actual:
                    if actual.dato.id == target_id:
                        bot_actual = actual.dato
                        encontrado = True
                        print(f"Bot '{bot_actual.nombre}' seleccionado.")
                        break
                    actual = actual.siguiente
                if not encontrado: print("ID no encontrado.")
            # Operación de encolado: Inserta mensajes en la cola respetando el límite de memoria dinámica
            elif comando == "/chat":
                if not bot_actual:
                    print("Error: Selecciona un bot primero usando /select [ID].")
                elif not args:
                    print("Error: Escribe un mensaje. Ejemplo: /chat hola")
                else:
                    print(f"\n[Pensando...] Conectando con Cohere usando el modelo '{bot_actual.modelo}'...")
                    try:
                        # 1. Llamamos al método real que acabamos de meter en modelos.py
                        respuesta_ia = bot_actual.enviar_mensaje_real(args)
                        
                        # 2. Mostramos la respuesta en pantalla
                        print(f"\n[{bot_actual.nombre}]: {respuesta_ia}")
                    except Exception as e:
                        # 3. Si no hay internet o la API Key está mal, capturamos el error
                        msg = f"Error de API Cohere: {str(e)}"
                        print(f"\n[!] {msg}")
                        # Lo guardamos en tu TDA de logs automático
                        registro_errores.registrar_error(msg)

            elif comando == "/current":
                if bot_actual:
                    print(f"\n--- CONTEXTO DE {bot_actual.nombre} ---")
                    # Recorrer la cola manualmente (sin destruirla)
                    actual = bot_actual.cola_mensajes.frente
                    if not actual: print("No hay mensajes aún.")
                    while actual:
                        print(f"- {actual.dato}")
                        actual = actual.siguiente
                else:
                    print("No hay bot seleccionado.")
            # Operación de restauración: Extrae (pop) el último estado de la pila y lo aplica al bot actual
            elif comando == "/undo":
                if bot_actual:
                    estado_anterior = bot_actual.pila_restauracion.pop()
                    if estado_anterior:
                        bot_actual.nombre = estado_anterior["nombre"]
                        bot_actual.modelo = estado_anterior["modelo"]
                        bot_actual.system_instruction = estado_anterior["system_instruction"]
                        print("Configuración restaurada con éxito.")
                    else:
                        print("No hay estados previos para restaurar.")
            elif comando == "/logs":
                registro_errores.mostrar_logs()

            else:
                print("Comando no reconocido.")

        except ValueError:
            msg = "Error de formato: Se esperaba un número ID."
            print(msg)
            registro_errores.registrar_error(msg)
        except Exception as e:
            msg = f"Error inesperado: {str(e)}"
            print(msg)
            registro_errores.registrar_error(msg)

if __name__ == "__main__":
    ejecutar()