# main.py

import os
import shlex
from estructuras import ListaDoble, ListaErrores
from modelos import Chatbot, guardar_datos, cargar_datos, inicializar_monitor_en_modelos
from arboles import ArbolNArio, ArbolAVL, ArbolB

# Inicialización del Sistema de Configuración Global
coleccion_bots = ListaDoble()
registro_errores = ListaErrores()
directorio_bots = ArbolNArio()
indice_bots = ArbolAVL()
indice_logs = ArbolB(grado_minimo=3)
registro_errores.arbol_indice = indice_logs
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
    print("\n" + "╔" + "═"*66 + "╗")
    print("║                   GEMINI MESH ORCHESTRATOR                       ║")
    print("║                         FASE II - TDA                            ║")
    print("╚" + "═"*66 + "╝")
    print(" [MÓDULO 1 & 2: DIRECTORIO Y AVL] ")
    print("   mkdir <ruta>          -> Crea una categoría (Ej: mkdir /Raiz/Ventas)")
    print("   tree                  -> Muestra el Árbol N-ario (Directorios/Bots)")
    print("   move <id> <ruta>      -> Mueve un bot de categoría (Ej: move 1 /Raiz/Ventas)")
    print("   find <id>             -> Búsqueda de alta velocidad en el Árbol AVL")
    print("   create                -> Instancia un nuevo perfil de Chatbot")
    print("   delete <id>           -> Purga total de un bot (Lista, AVL y N-Ario)")
    print("-" * 68)
    print(" [MÓDULO 3 & CORDENACIÓN] ")
    print("   select <id>           -> Selecciona el bot activo para interactuar")
    print("   chat                  -> Lanza el Prompt (Evalúa Árbol de Decisiones)")
    print("   undo                  -> Deshace el último cambio del bot activo (Pila)")
    print("-" * 68)
    print(" [MÓDULO 4 & 5: AUDITORÍA Y PERSISTENCIA] ")
    print("   log-range             -> Consulta rangos de fechas en el Árbol B")
    print("   log                   -> Muestra la Lista Enlazada de Errores")
    print("   save                  -> Sincroniza y guarda todo en datos.json")
    print("   exit                  -> Cierra el sistema")
    print("═" * 68)
    if bot_actual:
        print(f" 🤖 BOT ACTIVO: [{bot_actual.id}] {bot_actual.nombre} | Modelo: {bot_actual.modelo}")
    else:
        print(" ❌ NINGÚN BOT SELECCIONADO (Usa 'select <id>' antes de chatear)")
    print("═" * 68)

def ejecutar():
    global bot_actual
    
    # Módulo 4: Carga inicial de datos al encender el sistema
    cargar_datos(coleccion_bots, RUTA_ARCHIVO)

    actual = coleccion_bots.cabeza
    while actual:
        bot = actual.dato
        # Registrar en el Árbol AVL para búsquedas por ID en O(log N)
        indice_bots.insertar(bot.id, bot)
        # Registrar en el Árbol N-Ario en la carpeta Raíz por defecto
        directorio_bots.insertar_bot("/Raiz", bot)
        actual = actual.siguiente

    limpiar_pantalla()
    print("[*] Ecosistema cargado de forma persistente:")
    print(f"    -> {coleccion_bots.contar_nodos() if hasattr(coleccion_bots, 'contar_nodos') else 'Bots'} perfiles mapeados en Lista Doble, AVL y Árbol N-Ario.")
    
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
                
            elif comando == "mkdir":
                if len(tokens) < 2:
                    print("[!] Sintaxis incorrecta. Uso: mkdir /Raiz/NombreCategoria")
                    continue
                exito, mensaje = directorio_bots.crear_categoria(tokens[1])
                if exito:
                    print(f"[*] {mensaje}")
                else:
                    print(f"[!] Error de Directorio: {mensaje}")
                    registro_errores.registrar_error("DIRECTORY_CREATION_FAILED", f"Error al crear categoría: {mensaje}")
            
            # NUEVO COMANDO: TREE (Módulo 1)
            elif comando == "tree":
                print("\n" + "─"*50)
                print(" ESTRUCTURA DE DIRECTORIO DE CHATBOTS (ÁRBOL N-ARIO)")
                print("─"*50)
                directorio_bots.mostrar_arbol()
                print("─"*50)     
                
            # NUEVO COMANDO: FIND (Módulo 2 - Árbol AVL)
            elif comando == "find":
                if len(tokens) < 2:
                    print("[!] Sintaxis incorrecta. Uso: find <id>")
                    continue
                try:
                    target_id = int(tokens[1])
                    bot_encontrado, ruta_visitada = indice_bots.buscar_con_ruta(target_id)

                    # Imprimimos la ruta (ej: 10 -> 5 -> 8) como pide el profesor
                    ruta_str = " -> ".join(map(str, ruta_visitada))
                    print(f"\n[*] Recorrido de búsqueda binaria: {ruta_str}")

                    if bot_encontrado:
                        print(f"[*] ¡Bot Encontrado en tiempo O(log n)! Nombre: {bot_encontrado.nombre} | Modelo: {bot_encontrado.modelo}")
                    else:
                        print(f"[!] El bot con ID {target_id} no existe en el índice.")

                except ValueError:
                    print("[!] Error: El ID debe ser numérico.")   
            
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

                # Eliminar de la Lista Doble
                exito = coleccion_bots.eliminar(target_id)
                if exito:
                    # ¡AQUÍ ESTÁ EL REQUISITO! Eliminamos del AVL y del N-Ario
                    indice_bots.eliminar(target_id)
                    directorio_bots.eliminar_bot_n_ario(target_id)
                    
                    print(f"[*] El bot ID {target_id} fue purgado de la Lista, el Árbol AVL y el Árbol N-Ario.")
                else:
                    print(f"[!] Error: No se encontró el bot con ID {target_id}.")
                    registro_errores.registrar_error("ID_NOT_FOUND", f"Comando delete falló: ID {target_id} inexistente.")
            # NUEVO COMANDO: MOVE (Módulo 1 - Mover Bot en Árbol N-Ario)
            elif comando == "move":
                if len(tokens) < 3:
                    print("[!] Sintaxis incorrecta. Uso: move <id> </Nueva/Ruta>")
                    continue
                try:
                    target_id = int(tokens[1])
                    nueva_ruta = tokens[2]
                    
                    # Buscamos la referencia real del bot mediante nuestro veloz AVL
                    bot_ref, _ = indice_bots.buscar_con_ruta(target_id)
                    
                    if not bot_ref:
                        print(f"[!] Error: Bot con ID {target_id} no encontrado.")
                        continue
                        
                    exito_mov, msg_mov = directorio_bots.mover_bot(target_id, nueva_ruta, bot_ref)
                    if exito_mov:
                        print(f"[*] Éxito: {msg_mov}")
                    else:
                        print(f"[!] Fallo al mover: {msg_mov}")
                        
                except ValueError:
                    print("[!] El ID debe ser numérico.")     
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
            
            # NUEVO COMANDO: LOG-RANGE (Módulo 4 - Árbol B)
            elif comando == "log-range":
                if len(tokens) < 3:
                    print("[!] Sintaxis incorrecta. Uso: log-range \"YYYY-MM-DD\" \"YYYY-MM-DD\"")
                    print("    Ejemplo: log-range \"2026-05-20\" \"2026-05-25\"")
                    continue

                inicio = tokens[1]
                fin = tokens[2]

                # El motor de base de datos interno buscará los resultados en O(log n)
                resultados = indice_logs.buscar_rango(inicio, fin)

                print("\n" + "="*60)
                print(f" 🔎 RESULTADOS DE INDEXACIÓN B-TREE ({inicio} a {fin})")
                print("="*60)

                if not resultados:
                    print("   [No se encontraron registros de error en este rango de fechas]")
                else:
                    for r in resultados:
                        print(f"[{r[0]}] {r[1]}")
                print("="*60)
                
            # 9. COMANDO: EXIT-CHATBOT
            elif comando == "exit-chatbot":
                if bot_actual:
                    print(f"[*] Saliendo de la simulación del chatbot '{bot_actual.nombre}'.")
                    bot_actual = None
                else:
                    print("[!] No hay ningún bot seleccionado del cual salir.")

            # 10. COMANDO: EXIT (MÓDULO 4 GUARDADO)
            elif comando == "exit":
                print("\n" + "="*60)
                print("💾 PERSISTENCIA - GUARDANDO CONFIGURACIÓN GLOBAL")
                print("="*60)
                try:
                    # Forzar el guardado de toda la Lista Doble en el JSON configurado
                    guardar_datos(coleccion_bots, RUTA_ARCHIVO)
                    print(f" [*] Éxito: Ecosistema serializado correctamente en '{RUTA_ARCHIVO}'.")
                    print(" [*] Memoria liberada de forma segura. ¡Hasta luego!\n")
                except Exception as e:
                    print(f" [!] Error al guardar datos: {str(e)}")
                    registro_errores.registrar_error("SERIALIZATION_FAILURE", f"No se pudo guardar JSON: {str(e)}")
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
                    exito_arbol, msg_arbol = directorio_bots.insertar_bot("/Raiz", nuevo_bot)
                    indice_bots.insertar(nuevo_bot.id, nuevo_bot)
                    print(f"[*] Árbol N-ario: {msg_arbol}")
                    print(f"[*] Árbol AVL: Bot ID {nuevo_bot.id} indexado exitosamente.")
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