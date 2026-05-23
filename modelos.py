# modelos.py
from estructuras import Pila, Cola
from arboles import ArbolDecisiones
import cohere
import json
import os

# Monitor de errores global inyectado dinámicamente desde el orquestador
monitor_sistema = None

def inicializar_monitor_en_modelos(monitor):
    global monitor_sistema
    monitor_sistema = monitor


class Chatbot:
    """Módulo 1: Clase Entidad de un Chatbot. Posee punteros a sus estructuras hijas."""
    def __init__(self, id_bot, nombre, modelo, api_key, system_instruction, temperatura=0.7):
        self.id = id_bot
        self.nombre = nombre
        self.modelo = modelo
        self.api_key = api_key
        self.system_instruction = system_instruction
        self.temperatura = temperatura  # Requerido para el Módulo 3
        
        # Punteros explícitos a estructuras hijas (Requisito de Módulo 1)
        self.pila_restauracion = Pila()
        self.cola_mensajes = Cola(max_size=10)
        
        # Módulo 3: Motor de decisiones
        self.motor_decisiones = ArbolDecisiones()
        self.motor_decisiones.construir_arbol_por_defecto()

    def guardar_snapshot(self):
        """Módulo 3: Captura el estado actual de los atributos mutables y los apila."""
        snapshot = {
            "nombre": self.nombre,
            "modelo": self.modelo,
            "system_instruction": self.system_instruction,
            "temperatura": self.temperatura
        }
        self.pila_restauracion.push(snapshot)

    def to_dict(self):
        """Convierte el objeto a diccionario para guardarlo en JSON"""
        lista_cola = self.cola_mensajes.to_list() if hasattr(self.cola_mensajes, 'to_list') else []
        lista_pila = self.pila_restauracion.to_list() if hasattr(self.pila_restauracion, 'to_list') else []
        return {
            "id": self.id,
            "nombre": self.nombre,
            "modelo": self.modelo,
            "api_key": self.api_key,
            "system_instruction": self.system_instruction,
            "temperatura": self.temperatura,
            "cola_mensajes": lista_cola,
            "historial_cola": lista_cola,
            "pila_restauracion": lista_pila,
            "estados_pila": lista_pila
        }

    def enviar_mensaje(self, mensaje_usuario):
        """Módulo 2 y 3: Envía un mensaje a la API Chat V2 de Cohere evaluando el Árbol Binario."""
        try:
            co = cohere.Client(self.api_key)
            
            # =========================================================================
            # NUEVA LÓGICA MÓDULO 3: ÁRBOL BINARIO DE DECISIONES
            # Disparamos el árbol para evaluar el contexto y obtener el modificador.
            # =========================================================================
            sufijo_dinamico = self.motor_decisiones.evaluar_contexto()
            instruccion_final = self.system_instruction + sufijo_dinamico
            
            # =========================================================================
            # MIGRACIÓN EXIGIDA POR COHERE A CHAT API V2 
            # Los roles cambian a minúsculas ("system", "user", "assistant") 
            # =========================================================================
            messages_cohere = []
            
            # 1. Incluir instrucción del sistema (AHORA CON EL SUFIJO DINÁMICO)
            if instruccion_final:
                messages_cohere.append({"role": "system", "content": instruccion_final})
            
            # 2. Reconstruir el historial cronológico desde el TDA Cola
            actual = self.cola_mensajes.frente
            while actual:
                linea = actual.dato
                if linea.startswith("Usuario: "):
                    messages_cohere.append({"role": "user", "content": linea[9:]})
                elif linea.startswith("Bot: "):
                    messages_cohere.append({"role": "assistant", "content": linea[5:]})
                actual = actual.siguiente
                
            # 3. Incluir el prompt actual enviado por el usuario
            messages_cohere.append({"role": "user", "content": mensaje_usuario})
            
            # Llamada al nuevo endpoint v2 exigido por el servidor
            respuesta = co.v2.chat(
                model=self.modelo,
                messages=messages_cohere,
                temperature=self.temperatura
            )
            
            # Extracción súper robusta del contenido de respuesta según el formato de la API v2
            texto_respuesta = ""
            if hasattr(respuesta, 'message') and hasattr(respuesta.message, 'content'):
                if isinstance(respuesta.message.content, list):
                    for item in respuesta.message.content:
                        if hasattr(item, 'text'):
                            texto_respuesta += item.text
                        elif isinstance(item, dict) and 'text' in item:
                            texto_respuesta += item['text']
                else:
                    texto_respuesta = str(respuesta.message.content)
            
            # Fallback secundario de seguridad por si la estructura difiere en parches menores
            if not texto_respuesta.strip():
                texto_respuesta = str(respuesta).strip()
            
            # 4. Guardamos la iteración en tu TDA Cola local para mantener el contexto local
            self.cola_mensajes.enqueue(f"Usuario: {mensaje_usuario}")
            self.cola_mensajes.enqueue(f"Bot: {texto_respuesta}")
            
            return texto_respuesta
            
        except Exception as e:
            error_descripcion = f"Bot {self.id} falló: {str(e)}"
            if monitor_sistema:
                monitor_sistema.registrar_error("API_CONNECTION_FAILURE", error_descripcion)
            raise Exception(error_descripcion)

    # =========================================================================
    # ALIASES DE COMPATIBILIDAD (¡Aquí estaba el problema!)
    # Estas dos líneas conectan los nombres viejos de main.py con los nuevos.
    # =========================================================================
    enviar_mensaje_real = enviar_mensaje
    guardar_estado_pila = guardar_snapshot


# =========================================================================
# Funciones globales de persistencia (Fuera de la clase)
# =========================================================================

def guardar_datos(lista_doble, nombre_archivo="datos.json"):
    """Serializa la Lista Doblemente Enlazada completa recorriéndola secuencialmente."""
    datos = []
    actual = lista_doble.cabeza
    while actual:
        # Llama al método to_dict() del chatbot, el cual ya extrae la Pila y la Cola
        datos.append(actual.dato.to_dict())
        actual = actual.siguiente
    
    with open(nombre_archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def cargar_datos(lista_doble, nombre_archivo="datos.json"):
    """Lee el JSON y reconstruye la Lista Doble, las Colas y las Pilas internas."""
    if not os.path.exists(nombre_archivo) or os.path.getsize(nombre_archivo) == 0:
        # Si el archivo no existe, crea un bot por defecto para no iniciar vacío
        bot_defecto = Chatbot(
            id_bot=1,
            nombre="Cohere",
            modelo="command-a-plus-05-2026",
            api_key="TU_API_KEY_AQUI",
            system_instruction="Programador conciso",
            temperatura=0.7
        )
        lista_doble.insertar_final(bot_defecto)
        return

    with open(nombre_archivo, "r", encoding="utf-8") as f:
        try:
            datos = json.load(f)
            for d in datos:
                nuevo_bot = Chatbot(
                    d['id'], d['nombre'], d['modelo'], d['api_key'], 
                    d['system_instruction'], d.get('temperatura', 0.7)
                )
                
                # 1. Reconstruir TDA Cola (Historial de conversación)
                historial = d.get('cola_mensajes', d.get('historial_cola', []))
                for msg in historial:
                    nuevo_bot.cola_mensajes.enqueue(msg)

                # 2. Reconstruir TDA Pila (Snapshots de restauración / comando undo)
                estados = d.get('pila_restauracion', d.get('estados_pila', []))
                # Se insertan en orden inverso para que el tope de la pila quede idéntico
                for est in reversed(estados):
                    nuevo_bot.pila_restauracion.push(est)

                # 3. Insertar en la Lista Doblemente Enlazada principal
                lista_doble.insertar_final(nuevo_bot)
                
        except Exception as e:
            if monitor_sistema:
                monitor_sistema.registrar_error("JSON_LOAD_FAILURE", f"Error crítico al deserializar JSON: {str(e)}")