# main.py
import os
import shlex
from estructuras import ListaDoble, ListaErrores
from modelos import Chatbot, guardar_datos, cargar_datos, inicializar_monitor_en_modelos

# Inicialización del Sistema de Configuración Global
coleccion_bots = ListaDoble()
registro_errores = ListaErrores()
inicializar_monitor_en_modelos(registro_errores)

bot_actual = None
RUTA_ARCHIVO = "datos.json"  # Ruta por defecto según requerimientos

# Módulo 4: Carga dinámica de la ruta del JSON desde el archivo de configuración config.ini
try:
    if os.path.exists("config.ini"):
        with open("config.ini", "r", encoding="utf-8") as f:
            for linea in f:
                if "RUTA_DATOS" in linea:
                    RUTA_ARCHIVO = linea.split("=")[1].strip().replace('"', '')
except Exception as e:
    registro_errores.registrar_error("CONFIG_INI_FAILURE", f"No se pudo leer config.ini: {str(e)}")

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_interfaz_ascii():
    """Estética basada en caracteres ASCII para la separación de submenús e interfaz."""
    print("\n" + "╔" + "═"*58 + "╗")
    print("║                  GEMINI MESH ARCHITECTURE                ║")
    print("╚" + "═"*58 + "╝")
    print(f" Chatbot Activo Seleccionado: [ID: {bot_actual.id} | {bot_actual.nombre}]" if bot_actual else " Chatbot Activo Seleccionado: [Ninguno]")
    print("─"*60)
    print(" Operaciones de Consola de Comandos Disponibles:")
    print("  list                             - Mostrar red de chatbots")
    print("  select <id>                      - Fijar chatbot operacional")
    print("  chat \"<mensaje>\"                 - Interactuar con el bot activo")
    print("  edit <propiedad> \"<valor>\"       - Laboratorio de Personalidad")
    print("  delete <id>                      - Eliminar perfil del sistema")
    print("  undo                             - Deshacer cambios en el bot")
    print("  current                          - Ver contexto y datos del bot")
    print("  log                              - Abrir monitor de errores")
    print("  exit                             - Salir guardando cambios")
    print("  exit-chatbot                     - Deseleccionar bot actual")
    print("─"*60)

def ejecutar():
    global bot_actual
    
    # Módulo 4: Carga inicial de datos al encender el sistema
    cargar_datos(coleccion_bots, RUTA_ARCHIVO)
    limpiar_pantalla()

    while True:
        mostrar_interfaz_ascii()
        entrada = input("gemini-mesh> ").strip()
        
        if not entrada:
            continue

        try:
            # shlex procesa los argumentos respetando cadenas entrecomilladas limpiamente
            tokens = shlex.split(entrada)
            comando = tokens[0].lower()
            # Remueve barra inclinada si el profesor decide usar /list o list de forma indistinta
            if comando.startswith("/"):
                comando = comando[1:]

            # 1. COMANDO: LIST
            if comando == "list":
                print("\n" + "─"*50)
                print(f"{'ID':<5} | {'NOMBRE':<15} | {'MODELO':<25}")
                print("─"*50)
                actual = coleccion_bots.cabeza
                if not actual:
                    print(" No hay chatbots cargados en la estructura.")
                while actual:
                    print(f"{actual.dato.id:<5} | {actual.dato.nombre:<15} | {actual.dato.modelo:<25}")
                    actual = actual.siguiente
                print("─"*50)

            # 2. COMANDO: SELECT
            elif comando == "select":
                if len(tokens) < 2:
                    print("[!] Sintaxis incorrecta. Uso: select <id>")
                    continue
                # Validación obligatoria contra entradas alfabéticas erróneas (Módulo 6 Requisito)
                try:
                    target_id = int(tokens[1])
                except ValueError:
                    print("[!] Error de Entrada: El ID proporcionado debe ser un número entero.")
                    registro_errores.registrar_error("INVALID_INPUT_FORMAT", "Intento de selección con ID no entero.")
                    continue

                bot_encontrado = coleccion_bots.buscar(target_id)
                if bot_encontrado:
                    bot_actual = bot_encontrado
                    print(f"[*] Chatbot '{bot_actual.nombre}' seleccionado correctamente.")
                else:
                    print(f"[!] Error: El ID {target_id} no existe en la Lista Doble.")
                    registro_errores.registrar_error("ID_NOT_FOUND", f"Comando select falló: ID {target_id} inexistente.")

            # 3. COMANDO: CHAT
            elif comando == "chat":
                if not bot_actual:
                    print("[!] Operación Inválida: Primero debes seleccionar un bot con 'select <id>'")
                    continue
                if len(tokens) < 2:
                    print("[!] Sintaxis incorrecta. Uso: chat \"<mensaje>\"")
                    continue
                
                mensaje = " ".join(tokens[1:])
                print(f"\n[Pensando...] Conectando con los servidores usando {bot_actual.modelo}...")
                respuesta = bot_actual.enviar_mensaje_real(mensaje)
                print(f"\n[{bot_actual.nombre}]: {respuesta}")

            # 4. COMANDO: EDIT (LABORATORIO DE PERSONALIDAD)
            elif comando == "edit":
                if not bot_actual:
                    print("[!] Operación Inválida: Selecciona un bot primero.")
                    continue
                if len(tokens) < 3:
                    print("[!] Sintaxis incorrecta. Uso: edit <propiedad> \"<valor>\"")
                    print("    Propiedades: nombre, modelo, system_instruction, temperatura")
                    continue
                
                propiedad = tokens[1].lower()
                valor = tokens[2]

                # Módulo 3: Guardamos una instantánea en la Pila antes de alterar variables
                bot_actual.guardar_snapshot()

                if propiedad == "nombre":
                    bot_actual.nombre = valor
                elif propiedad == "modelo":
                    bot_actual.modelo = valor
                elif propiedad == "system_instruction":
                    bot_actual.system_instruction = valor
                elif propiedad == "temperatura":
                    try:
                        bot_actual.temperatura = float(valor)
                    except ValueError:
                        print("[!] Error: La temperatura debe ser un número flotante (ej: 0.7).")
                        bot_actual.pila_restauracion.pop() # Cancelamos el snapshot erróneo
                        continue
                else:
                    print("[!] Propiedad no identificada. Use: nombre, modelo, system_instruction o temperatura.")
                    bot_actual.pila_restauracion.pop()
                    continue
                
                print(f"[*] Modificación aplicada con éxito. Estado previo apilado.")

            # 5. COMANDO: DELETE
            elif comando == "delete":
                if len(tokens) < 2:
                    print("[!] Sintaxis incorrecta. Uso: delete <id>")
                    continue
                try:
                    target_id = int(tokens[1])
                except ValueError:
                    print("[!] Error de Entrada: El ID debe ser numérico.")
                    continue

                if bot_actual and bot_actual.id == target_id:
                    bot_actual = None  # Deseleccionamos si borramos el activo

                exito = coleccion_bots.eliminar(target_id)
                if exito:
                    print(f"[*] El nodo con ID {target_id} y sus estructuras hijas han sido purgados de la memoria.")
                else:
                    print(f"[!] Error: No se encontró el bot con ID {target_id}.")
                    registro_errores.registrar_error("ID_NOT_FOUND", f"Comando delete falló: ID {target_id} inexistente.")

            # 6. COMANDO: UNDO (MÓDULO 3 PILAS)
            elif comando == "undo":
                if not bot_actual:
                    print("[!] Operación Inválida: Seleccione un bot activo.")
                    continue
                
                snapshot_anterior = bot_actual.pila_restauracion.pop()
                if snapshot_anterior:
                    bot_actual.nombre = snapshot_anterior["nombre"]
                    bot_actual.modelo = snapshot_anterior["modelo"]
                    bot_actual.system_instruction = snapshot_anterior["system_instruction"]
                    bot_actual.temperatura = snapshot_anterior["temperatura"]
                    print("[*] Éxito: Pila desapilada (pop). Estado anterior restaurado.")
                else:
                    print("[!] Información: No existen estados de configuración en la Pila para este bot.")

            # 7. COMANDO: CURRENT
            elif comando == "current":
                if not bot_actual:
                    print("[!] No hay ningún chatbot seleccionado en este momento.")
                    continue
                print("\n" + "─"*50)
                print(f" DATOS DE CONFIGURACIÓN DEL BOT ACTUAL (ID: {bot_actual.id})")
                print("─"*50)
                print(f" Nombre del perfil : {bot_actual.nombre}")
                print(f" Modelo de motor   : {bot_actual.modelo}")
                print(f" API Key asignada  : {'*'*len(bot_actual.api_key[:10])}... (Protegida)")
                print(f" Prompt del Sistema: '{bot_actual.system_instruction}'")
                print(f" Temperatura       : {bot_actual.temperatura}")
                print("─"*50)
                print(f" CONTENIDO EN MEMORIA DE LA COLA DE CONTEXTO (Size: {bot_actual.cola_mensajes.size}):")
                bot_actual.cola_mensajes.mostrar_contenido()
                print("─"*50)

            # 8. COMANDO: LOG (MÓDULO 5)
            elif comando == "log" or comando == "logs":
                registro_errores.mostrar_logs()

            # 9. COMANDO: EXIT-CHATBOT
            elif comando == "exit-chatbot":
                if bot_actual:
                    print(f"[*] Saliendo de la simulación del chatbot '{bot_actual.nombre}'.")
                    bot_actual = None
                else:
                    print("[!] No hay ningún bot seleccionado del cual salir.")

            # 10. COMANDO: EXIT (MÓDULO 4 GUARDADO)
            elif comando == "exit":
                print("\n[*] Guardando instantánea de la red de chatbots y estructuras...")
                guardar_datos(coleccion_bots, RUTA_ARCHIVO)
                print("[*] Liberando memoria RAM dinámica de punteros. Programa cerrado de forma segura.")
                break

            # COMANDO ADICIONAL DE CREACIÓN DINÁMICA DE PERFILES
            elif comando == "create":
                print("\n--- ASISTENTE DE CREACIÓN DE NUEVO BOT ---")
                try:
                    nuevo_id = int(input("Ingrese ID único numérico: "))
                    if coleccion_bots.buscar(nuevo_id):
                        print("[!] Error: Ese ID ya se encuentra asignado.")
                        continue
                    nombre = input("Ingrese Nombre del perfil: ").strip()
                    modelo = input("Ingrese Identificador del modelo (ej: command-a-plus-05-2026): ").strip()
                    key = input("Ingrese su API Key real de Cohere: ").strip()
                    prompt = input("Ingrese System Instruction (Prompt Base): ").strip()
                    
                    nuevo_bot = Chatbot(nuevo_id, nombre, modelo, key, prompt)
                    coleccion_bots.insertar_final(nuevo_bot)
                    print("[*] Éxito: Nuevo nodo registrado en la Lista Enlazada Doble.")
                except ValueError:
                    print("[!] Error de Formato: El ID de creación debe ser enteramente numérico.")

            else:
                print("[!] Comando desconocido o sintaxis errónea. Revise el panel de ayuda.")

        except Exception as e:
            err_msg = f"Fallo de sintaxis en comando: {str(e)}"
            print(f"[!] Error de Entrada de Datos.")
            registro_errores.registrar_error("COMMAND_EXECUTION_ERROR", err_msg)

if __name__ == "__main__":
    ejecutar()