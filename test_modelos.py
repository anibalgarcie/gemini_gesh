from estructuras import ListaDoble
from modelos import Chatbot, guardar_datos, cargar_datos
import os

def probar_modelos():
    mi_lista = ListaDoble()

    print("--- 1. Probando Carga de Datos (o creación de defecto) ---")
    cargar_datos(mi_lista)
    
    actual = mi_lista.cabeza
    if actual:
        bot = actual.dato
        print(f"Bot cargado: {bot.nombre} (ID: {bot.id})")
        
        print("\n--- 2. Probando Pila de Restauración interna ---")
        # Guardamos estado actual antes de "cambiarlo"
        bot.guardar_estado_pila()
        print("Estado original guardado en la pila.")
        
        bot.nombre = "Nombre Editado"
        print(f"Nombre cambiado a: {bot.nombre}")
        
        # Restauramos
        ultimo_estado = bot.pila_restauracion.pop()
        if ultimo_estado:
            bot.nombre = ultimo_estado["nombre"]
            print(f"Nombre restaurado desde la pila: {bot.nombre}")

        print("\n--- 3. Probando persistencia JSON ---")
        # Creamos un segundo bot para ver si se guarda la lista completa
        nuevo_bot = Chatbot(2, "Asistente Pro", "gemini-1.5-pro", "KEY-456", "Eres experto.")
        mi_lista.insertar_final(nuevo_bot)
        
        guardar_datos(mi_lista)
        if os.path.exists("datos.json"):
            print("¡Éxito! El archivo 'datos.json' ha sido creado y actualizado.")
        else:
            print("Error: No se encontró el archivo JSON.")

if __name__ == "__main__":
    probar_modelos()