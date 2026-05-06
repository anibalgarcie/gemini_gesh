# Nodo básico para estructuras lineales con punteros siguiente y anterior
class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None
        self.anterior = None  # Se usa para la Lista Doble
# TDA Pila (LIFO): Gestiona la restauración de estados previos del bot (Módulo 3)
class Pila:
    def __init__(self):
        self.tope = None

    def push(self, dato):
        nuevo = Nodo(dato)
        nuevo.siguiente = self.tope
        self.tope = nuevo

    def pop(self):
        if self.tope is None:
            return None
        aux = self.tope.dato
        self.tope = self.tope.siguiente
        return aux
# TDA Cola (FIFO): Gestiona la ventana de contexto de los últimos N mensajes (Módulo 2)
class Cola:
    def __init__(self, max_size=10):
        self.frente = None
        self.final = None
        self.size = 0
        self.max_size = max_size

    def enqueue(self, mensaje):
        # Si la cola está llena, sacamos el más viejo (Pautas Módulo 2)
        if self.size >= self.max_size:
            self.dequeue()
        
        nuevo = Nodo(mensaje)
        if self.final is None:
            self.frente = self.final = nuevo
        else:
            self.final.siguiente = nuevo
            self.final = nuevo
        self.size += 1

    def dequeue(self):
        if self.frente is None:
            return None
        aux = self.frente.dato
        self.frente = self.frente.siguiente
        if self.frente is None:
            self.final = None
        self.size -= 1
        return aux
# TDA Lista Enlazada Doble: Estructura principal para la gestión de perfiles de chatbots (Módulo 1)
class ListaDoble:
    def __init__(self):
        self.cabeza = None
        self.cola = None

    def insertar_final(self, bot):
        nuevo = Nodo(bot)
        if self.cabeza is None:
            self.cabeza = self.cola = nuevo
        else:
            nuevo.anterior = self.cola
            self.cola.siguiente = nuevo
            self.cola = nuevo

    def eliminar(self, id_bot):
        actual = self.cabeza
        while actual:
            if actual.dato.id == id_bot:
                if actual.anterior:
                    actual.anterior.siguiente = actual.siguiente
                else:
                    self.cabeza = actual.siguiente
                
                if actual.siguiente:
                    actual.siguiente.anterior = actual.anterior
                else:
                    self.cola = actual.anterior
                return True
            actual = actual.siguiente
        return False
# TDA Lista Simple: Registro cronológico de incidencias y errores del sistema (Módulo 5)
class ListaSimpleLog:
    def __init__(self):
        self.cabeza = None

    def registrar_error(self, mensaje):
        nuevo = Nodo(mensaje)
        # Insertamos al inicio para ver el error más reciente primero
        nuevo.siguiente = self.cabeza
        self.cabeza = nuevo

    def mostrar_logs(self):
        actual = self.cabeza
        if not actual:
            print("No hay errores registrados.")
            return
        print("\n--- REGISTRO DE INCIDENCIAS (LOG) ---")
        while actual:
            print(f"[!] {actual.dato}")
            actual = actual.siguiente