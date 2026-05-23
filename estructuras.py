import datetime

# ==========================================
# MÓDULO 5: TDA REGISTRO DE ERRORES (LOGS)
# ==========================================
class NodoError:
    """Nodo para la Lista Enlazada Simple de errores cronológicos"""
    def __init__(self, codigo_error, descripcion):
        self.fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.codigo_error = codigo_error
        self.descripcion = descripcion
        self.siguiente = None

class ListaErrores:
    """Lista Enlazada Simple para auditoría del sistema"""
    def __init__(self):
        self.cabeza = None
        self.arbol_indice = None  # NUEVO: Puntero al B-Tree de Indexación

    def registrar_error(self, codigo, descripcion):
        """Inserta un nuevo error al final y lo indexa en el Árbol B"""
        nuevo_nodo = NodoError(codigo, descripcion)
        
        # NUEVO: Si el B-Tree está conectado, indexamos el error usando el timestamp
        if self.arbol_indice:
            mensaje_log = f"CÓDIGO: {codigo} | {descripcion}"
            self.arbol_indice.insertar(nuevo_nodo.fecha_hora, mensaje_log)

        # Lógica original de la lista
        if not self.cabeza:
            self.cabeza = nuevo_nodo
            return
        actual = self.cabeza
        while actual.siguiente:
            actual = actual.siguiente
        actual.siguiente = nuevo_nodo

    def mostrar_logs(self):
        """Recorre la lista mostrando los fallos registrados"""
        if not self.cabeza:
            print("\n[Monitor] No se han registrado errores en esta sesión.")
            return
        print("\n" + "="*60)
        print("          MONITOR DE SISTEMA - LOG DE ERRORES")
        print("="*60)
        actual = self.cabeza
        while actual:
            print(f"[{actual.fecha_hora}] CÓDIGO: {actual.codigo_error} | {actual.descripcion}")
            actual = actual.siguiente
        print("="*60)


# ==========================================
# MÓDULO 1: ESTRUCTURAS LINEALES DEL SISTERMA
# ==========================================
class NodoDoble:
    """Nodo para la Lista Enlazada Doble de Chatbots"""
    def __init__(self, dato):
        self.dato = dato  # Almacena el objeto Chatbot
        self.siguiente = None
        self.anterior = None

class ListaDoble:
    """TDA Lista Enlazada Doble para gestión dinámica de bots"""
    def __init__(self):
        self.cabeza = None
        self.cola = None

    def insertar_final(self, dato):
        nuevo_nodo = NodoDoble(dato)
        if not self.cabeza:
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        else:
            self.cola.siguiente = nuevo_nodo
            nuevo_nodo.anterior = self.cola
            self.cola = nuevo_nodo

    def buscar(self, id_bot):
        """Busca un chatbot por su ID Único"""
        actual = self.cabeza
        while actual:
            if actual.dato.id == id_bot:
                return actual.dato
            actual = actual.siguiente
        return None

    def eliminar(self, id_bot):
        """Elimina un nodo liberando sus punteros y memoria interna"""
        actual = self.cabeza
        while actual:
            if actual.dato.id == id_bot:
                # Si es el único nodo
                if actual == self.cabeza and actual == self.cola:
                    self.cabeza = None
                    self.cola = None
                # Si es la cabeza
                elif actual == self.cabeza:
                    self.cabeza = self.cabeza.siguiente
                    self.cabeza.anterior = None
                # Si es la cola
                elif actual == self.cola:
                    self.cola = self.cola.anterior
                    self.cola.siguiente = None
                # Si está en el medio
                else:
                    actual.anterior.siguiente = actual.siguiente
                    actual.siguiente.anterior = actual.anterior
                return True
            actual = actual.siguiente
        return False


class NodoSimple:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


class Pila:
    """TDA Pila (LIFO) para almacenar snapshots de configuración"""
    def __init__(self):
        self.tope = None

    def push(self, dato):
        nuevo_nodo = NodoSimple(dato)
        nuevo_nodo.siguiente = self.tope
        self.tope = nuevo_nodo

    def pop(self):
        if self.is_empty():
            return None
        valor = self.tope.dato
        self.tope = self.tope.siguiente
        return valor

    def is_empty(self):
        return self.tope is None

    def to_list(self):
        """Convierte la pila a una lista para poder serializarla a JSON"""
        elementos = []
        actual = self.tope
        while actual:
            elementos.append(actual.dato)
            actual = actual.siguiente
        return elementos

    def cargar_desde_lista(self, lista_elementos):
        """Reconstruye la pila respetando el orden inverso del LIFO"""
        self.tope = None
        for elemento in reversed(lista_elementos):
            self.push(elemento)


class Cola:
    """TDA Cola (FIFO) con tamaño máximo fijo para ventana de contexto"""
    def __init__(self, max_size=10):
        self.frente = None
        self.final = None
        self.max_size = max_size
        self.size = 0

    def enqueue(self, dato):
        """Inserta un elemento. Si excede el tamaño máximo, desencola el más antiguo automáticamente"""
        nuevo_nodo = NodoSimple(dato)
        
        if self.size >= self.max_size:
            self.dequeue()  # Libera el espacio del mensaje más antiguo automáticamente

        if self.is_empty():
            self.frente = nuevo_nodo
            self.final = nuevo_nodo
        else:
            self.final.siguiente = nuevo_nodo
            self.final = nuevo_nodo
        self.size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        valor = self.frente.dato
        self.frente = self.frente.siguiente
        if self.frente is None:
            self.final = None
        self.size -= 1
        return valor

    def is_empty(self):
        return self.frente is None

    def mostrar_contenido(self):
        """Muestra los elementos ordenados desde el frente (antiguo) al final (reciente)"""
        if self.is_empty():
            print("   [Historial vacío]")
            return
        actual = self.frente
        while actual:
            print(f"   {actual.dato}")
            actual = actual.siguiente

    def to_list(self):
        """Convierte la cola a una lista plana para preservarla en el JSON"""
        elementos = []
        actual = self.frente
        while actual:
            elementos.append(actual.dato)
            actual = actual.siguiente
        return elementos