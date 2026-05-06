from estructuras import Pila, Cola, ListaDoble

def probar_sistema():
    print("--- Probando PILA (LIFO) ---")
    p = Pila()
    p.push("Config 1")
    p.push("Config 2")
    print(f"Debe salir 'Config 2': {p.pop()}")

    print("\n--- Probando COLA (FIFO - Max 3 para prueba) ---")
    # Probamos con max_size=3 para ver si el 4to borra al 1ro
    c = Cola(max_size=3)
    c.enqueue("Mensaje 1")
    c.enqueue("Mensaje 2")
    c.enqueue("Mensaje 3")
    c.enqueue("Mensaje 4") # El Mensaje 1 debería desaparecer
    print(f"Debe salir 'Mensaje 2' (porque el 1 se borró): {c.dequeue()}")

    print("\n--- Probando LISTA DOBLE ---")
    class BotDummy: # Clase vacía solo para probar
        def __init__(self, id, nombre):
            self.id = id
            self.nombre = nombre

    ld = ListaDoble()
    ld.insertar_final(BotDummy(1, "Bot A"))
    ld.insertar_final(BotDummy(2, "Bot B"))
    
    # Verificar navegación doble
    print(f"Cabeza: {ld.cabeza.dato.nombre}")
    print(f"Siguiente de Cabeza: {ld.cabeza.siguiente.dato.nombre}")
    print(f"Anterior de Cola: {ld.cola.anterior.dato.nombre}")

if __name__ == "__main__":
    probar_sistema()