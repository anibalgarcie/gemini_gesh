from estructuras import Pila, Cola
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
# Serialización del objeto para persistencia en archivos JSON (Módulo 4)
    def to_dict(self):
        """Convierte el objeto a diccionario para guardarlo en JSON"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "modelo": self.modelo,
            "api_key": self.api_key,
            "system_instruction": self.system_instruction
        }

def guardar_datos(lista_doble, nombre_archivo="datos.json"):
    datos = []
    actual = lista_doble.cabeza
    while actual:
        datos.append(actual.dato.to_dict())
        actual = actual.siguiente
    
    with open(nombre_archivo, "w") as f:
        json.dump(datos, f, indent=4)
# Reconstruye las estructuras de datos a partir del archivo JSON al iniciar el programa
def cargar_datos(lista_doble, nombre_archivo="datos.json"):
    if not os.path.exists(nombre_archivo):
        # Datos por defecto (Pauta 10)
        bot_inicial = Chatbot(1, "Gemini Basico", "gemini-1.5-flash", "ABC-123", "Eres un asistente.")
        lista_doble.insertar_final(bot_inicial)
        return

    with open(nombre_archivo, "r") as f:
        try:
            datos = json.load(f)
            for d in datos:
                nuevo_bot = Chatbot(d['id'], d['nombre'], d['modelo'], d['api_key'], d['system_instruction'])
                lista_doble.insertar_final(nuevo_bot)
        except json.JSONDecodeError:
            pass