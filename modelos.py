from estructuras import Pila, Cola
import cohere
import json
import os

# Representación POO de un Chatbot. Contiene sus propios TDAs hijos para mensajes y estados
class Chatbot:
    def __init__(self, id_bot, nombre, modelo, api_key, system_instruction):
        self.id = id_bot
        self.nombre = nombre
        self.modelo = modelo
        self.api_key = api_key
        self.system_instruction = system_instruction
        
        # Estructuras hijas (Módulo 1 de las pautas)
        self.pila_restauracion = Pila()
        self.cola_mensajes = Cola(max_size=10)

    def guardar_estado_pila(self):
        """Guarda la configuración actual antes de un cambio (para el /undo)"""
        estado = {
            "nombre": self.nombre,
            "modelo": self.modelo,
            "system_instruction": self.system_instruction
        }
        self.pila_restauracion.push(estado)

    def to_dict(self):
        """Convierte el objeto a diccionario para guardarlo en JSON"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "modelo": self.modelo,
            "api_key": self.api_key,
            "system_instruction": self.system_instruction
        }

    # ¡CORREGIDO!: Ahora este método está correctamente indentado DENTRO de la clase Chatbot
    def enviar_mensaje_real(self, mensaje_usuario):
        """Se conecta a la API v2 de Cohere extrayendo correctamente el contenido en modelos con razonamiento"""
        # 1. Inicializamos el cliente v2
        co = cohere.ClientV2(self.api_key)
        
        # 2. Enviamos la petición con la estructura de roles
        respuesta = co.chat(
            model=self.modelo,
            messages=[
                {"role": "system", "content": self.system_instruction},
                {"role": "user", "content": mensaje_usuario}
            ]
        )
        
        # 3. ¡CORREGIDO!: Recorremos el contenido para extraer textualmente la respuesta final
        # Esto evita el error si el primer elemento es el proceso de pensamiento (thinking)
        texto_respuesta = ""
        for item in respuesta.message.content:
            # Buscamos el elemento que contenga el texto final de la respuesta
            if hasattr(item, 'text') and item.text:
                texto_respuesta = item.text
                break
        
        # Si por algún motivo la estructura cambia, usamos un respaldo seguro string
        if not texto_respuesta:
            texto_respuesta = str(respuesta.message.content)

        # 4. Guardamos en tu TDA Cola (Contexto)
        self.cola_mensajes.enqueue(f"Usuario: {mensaje_usuario}")
        self.cola_mensajes.enqueue(f"Bot: {texto_respuesta}")
        
        return texto_respuesta


# Funciones globales de persistencia (Estas van fuera de la clase)

def guardar_datos(lista_doble, nombre_archivo="datos.json"):
    datos = []
    actual = lista_doble.cabeza
    while actual:
        datos.append(actual.dato.to_dict())
        actual = actual.siguiente
    
    with open(nombre_archivo, "w") as f:
        json.dump(datos, f, indent=4)

def cargar_datos(lista_doble, nombre_archivo="datos.json"):
    # Si el archivo no existe o está vacío, simplemente no cargamos nada y dejamos la lista limpia
    if not os.path.exists(nombre_archivo):
        return

    with open(nombre_archivo, "r") as f:
        try:
            datos = json.load(f)
            # Si el archivo JSON tiene corchetes vacíos [], no hacemos nada
            if not datos:
                return
                
            for d in datos:
                nuevo_bot = Chatbot(d['id'], d['nombre'], d['modelo'], d['api_key'], d['system_instruction'])
                lista_doble.insertar_final(nuevo_bot)
        except json.JSONDecodeError:
            pass  # Si el archivo está corrupto o vacío, evita que el programa falle