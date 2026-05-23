# arboles.py

# =========================================================================
# MÓDULO 1: DIRECTORIO JERÁRQUICO - TDA ÁRBOL N-ARIO
# =========================================================================

class NodoNArio:
    """Nodo del Árbol N-ario. Puede ser una Categoría (nodo interno) o un Chatbot (nodo hoja)."""
    def __init__(self, nombre, es_categoria=True, chatbot_ref=None):
        self.nombre = nombre
        self.es_categoria = es_categoria  # True = Carpeta, False = Chatbot instanciado
        self.chatbot = chatbot_ref        # Puntero de memoria hacia el objeto Chatbot real
        self.hijos = []                   # Lista dinámica de punteros a nodos hijos

class ArbolNArio:
    """TDA Árbol N-ario para categorización de perfiles de IA"""
    def __init__(self):
        # Todo sistema jerárquico debe tener una raíz principal
        self.raiz = NodoNArio("Raiz")

    def _parsear_ruta(self, ruta):
        """Método privado: Divide la cadena '/Raiz/Ventas' en una lista ['Raiz', 'Ventas']"""
        # Elimina barras en los extremos y filtra espacios vacíos
        return [parte for parte in ruta.strip("/").split("/") if parte]

    def buscar_nodo(self, ruta):
        """Navega por el árbol desde la raíz hasta encontrar la ruta especificada."""
        partes = self._parsear_ruta(ruta)
        
        # Validación de que la ruta comience por la raíz
        if not partes or partes[0].lower() != self.raiz.nombre.lower():
            return None
        
        actual = self.raiz
        # Recorremos nivel por nivel
        for parte in partes[1:]:
            encontrado = False
            for hijo in actual.hijos:
                if hijo.nombre.lower() == parte.lower():
                    actual = hijo
                    encontrado = True
                    break
            if not encontrado:
                return None  # La ruta se rompió, no existe
        return actual

    def crear_categoria(self, ruta_completa):
        """Comando mkdir: Crea de forma dinámica las carpetas faltantes en la ruta."""
        partes = self._parsear_ruta(ruta_completa)
        if not partes or partes[0].lower() != self.raiz.nombre.lower():
            return False, "Toda ruta debe comenzar desde '/Raiz'."
        
        actual = self.raiz
        for parte in partes[1:]:
            nodo_siguiente = None
            # Buscar si la subcarpeta ya existe
            for hijo in actual.hijos:
                if hijo.nombre.lower() == parte.lower():
                    nodo_siguiente = hijo
                    break
            
            # Si existe, avanzamos. Si no existe, la creamos y la enlazamos
            if nodo_siguiente:
                if not nodo_siguiente.es_categoria:
                    return False, f"El nombre '{nodo_siguiente.nombre}' está ocupado por un bot."
                actual = nodo_siguiente
            else:
                nuevo_nodo = NodoNArio(parte)
                actual.hijos.append(nuevo_nodo)
                actual = nuevo_nodo
                
        return True, "Categoría creada/verificada con éxito en la estructura."

    def insertar_bot(self, ruta_carpeta, chatbot_objeto):
        """Inserta un bot (Nodo Hoja) en la categoría especificada."""
        carpeta = self.buscar_nodo(ruta_carpeta)
        if not carpeta:
            return False, f"La carpeta '{ruta_carpeta}' no existe."
        if not carpeta.es_categoria:
            return False, "No se puede insertar un bot dentro de otro bot."
        
        # Creamos el nodo tipo hoja referenciando al objeto en memoria
        nuevo_nodo_bot = NodoNArio(chatbot_objeto.nombre, es_categoria=False, chatbot_ref=chatbot_objeto)
        carpeta.hijos.append(nuevo_nodo_bot)
        return True, "Chatbot anexado correctamente al directorio."

    def mostrar_arbol(self, nodo=None, prefijo=""):
        """Comando tree: Imprime el árbol recursivamente con estética de terminal Linux."""
        if nodo is None:
            nodo = self.raiz
            print(f"📁 {nodo.nombre}/")
        
        for i, hijo in enumerate(nodo.hijos):
            es_ultimo = (i == len(nodo.hijos) - 1)
            conector = "└── " if es_ultimo else "├── "
            
            if hijo.es_categoria:
                print(f"{prefijo}{conector}📁 {hijo.nombre}/")
                extension = "    " if es_ultimo else "│   "
                self.mostrar_arbol(hijo, prefijo + extension)
            else:
                # Si es un Bot, imprimimos sus datos
                bot = hijo.chatbot
                print(f"{prefijo}{conector}🤖 {hijo.nombre} [ID: {bot.id} | Modelo: {bot.modelo}]")
    def eliminar_bot_n_ario(self, id_bot, nodo=None):
        """Busca y elimina un bot (hoja) del Árbol N-ario usando recursividad."""
        if nodo is None:
            nodo = self.raiz
        
        for i, hijo in enumerate(nodo.hijos):
            if not hijo.es_categoria and hijo.chatbot.id == id_bot:
                nodo.hijos.pop(i) # Lo elimina de la carpeta actual
                return True
            if hijo.es_categoria:
                if self.eliminar_bot_n_ario(id_bot, hijo):
                    return True
        return False

    def mover_bot(self, id_bot, nueva_ruta, bot_ref):
        """Saca al bot de su carpeta actual y lo inserta en una nueva."""
        self.eliminar_bot_n_ario(id_bot)
        return self.insertar_bot(nueva_ruta, bot_ref)

# =========================================================================
# MÓDULO 2: ÍNDICE DE BÚSQUEDA RÁPIDA - TDA ÁRBOL AVL
# =========================================================================

class NodoAVL:
    """Nodo binario que almacena el ID como clave de ordenamiento y la referencia al Bot."""
    def __init__(self, id_bot, chatbot_ref):
        self.id_bot = id_bot
        self.chatbot = chatbot_ref  # Puntero al objeto original
        self.izquierdo = None
        self.derecho = None
        self.altura = 1  # Requerido para calcular el factor de balance

class ArbolAVL:
    """Árbol Binario de Búsqueda Balanceado (AVL) para indexación de O(log n)."""
    def __init__(self):
        self.raiz = None

    def _altura(self, nodo):
        if not nodo: return 0
        return nodo.altura

    def _balance(self, nodo):
        if not nodo: return 0
        return self._altura(nodo.izquierdo) - self._altura(nodo.derecho)

    def _rotacion_derecha(self, z):
        y = z.izquierdo
        T3 = y.derecho
        # Realizar rotación
        y.derecho = z
        z.izquierdo = T3
        # Actualizar alturas
        z.altura = 1 + max(self._altura(z.izquierdo), self._altura(z.derecho))
        y.altura = 1 + max(self._altura(y.izquierdo), self._altura(y.derecho))
        return y

    def _rotacion_izquierda(self, z):
        y = z.derecho
        T2 = y.izquierdo
        # Realizar rotación
        y.izquierdo = z
        z.derecho = T2
        # Actualizar alturas
        z.altura = 1 + max(self._altura(z.izquierdo), self._altura(z.derecho))
        y.altura = 1 + max(self._altura(y.izquierdo), self._altura(y.derecho))
        return y

    def insertar(self, id_bot, chatbot_ref):
        """Método público para insertar. Llama al recursivo."""
        self.raiz = self._insertar_recursivo(self.raiz, id_bot, chatbot_ref)

    def _insertar_recursivo(self, nodo, id_bot, chatbot_ref):
        # 1. Inserción normal de Árbol Binario de Búsqueda
        if not nodo:
            return NodoAVL(id_bot, chatbot_ref)
        
        if id_bot < nodo.id_bot:
            nodo.izquierdo = self._insertar_recursivo(nodo.izquierdo, id_bot, chatbot_ref)
        elif id_bot > nodo.id_bot:
            nodo.derecho = self._insertar_recursivo(nodo.derecho, id_bot, chatbot_ref)
        else:
            return nodo # No se permiten IDs duplicados

        # 2. Actualizar altura del nodo ancestro
        nodo.altura = 1 + max(self._altura(nodo.izquierdo), self._altura(nodo.derecho))

        # 3. Obtener el factor de balance
        balance = self._balance(nodo)

        # 4. Balancear el árbol si es necesario (4 Casos de Rotación)
        # Caso Izquierda-Izquierda
        if balance > 1 and id_bot < nodo.izquierdo.id_bot:
            return self._rotacion_derecha(nodo)
        # Caso Derecha-Derecha
        if balance < -1 and id_bot > nodo.derecho.id_bot:
            return self._rotacion_izquierda(nodo)
        # Caso Izquierda-Derecha
        if balance > 1 and id_bot > nodo.izquierdo.id_bot:
            nodo.izquierdo = self._rotacion_izquierda(nodo.izquierdo)
            return self._rotacion_derecha(nodo)
        # Caso Derecha-Izquierda
        if balance < -1 and id_bot < nodo.derecho.id_bot:
            nodo.derecho = self._rotacion_derecha(nodo.derecho)
            return self._rotacion_izquierda(nodo)

        return nodo

    def buscar_con_ruta(self, id_bot):
        """
        Busca un bot por ID. 
        Retorna: (Objeto Chatbot, Lista de IDs visitados) para cumplir la pauta de mostrar el recorrido.
        """
        visitados = []
        actual = self.raiz
        
        while actual:
            visitados.append(actual.id_bot)
            if actual.id_bot == id_bot:
                return actual.chatbot, visitados
            elif id_bot < actual.id_bot:
                actual = actual.izquierdo
            else:
                actual = actual.derecho
                
        return None, visitados
    def _nodo_minimo(self, nodo):
        if nodo is None or nodo.izquierdo is None:
            return nodo
        return self._nodo_minimo(nodo.izquierdo)

    def eliminar(self, id_bot):
        """Método público para eliminar un nodo del AVL manteniendo el balance."""
        self.raiz = self._eliminar_recursivo(self.raiz, id_bot)

    def _eliminar_recursivo(self, nodo, id_bot):
        if not nodo:
            return nodo

        # 1. Búsqueda estándar de BST
        if id_bot < nodo.id_bot:
            nodo.izquierdo = self._eliminar_recursivo(nodo.izquierdo, id_bot)
        elif id_bot > nodo.id_bot:
            nodo.derecho = self._eliminar_recursivo(nodo.derecho, id_bot)
        else:
            # Nodo encontrado. Casos con 0, 1 o 2 hijos.
            if nodo.izquierdo is None:
                temp = nodo.derecho
                nodo = None
                return temp
            elif nodo.derecho is None:
                temp = nodo.izquierdo
                nodo = None
                return temp
            
            # Nodo con dos hijos: obtener el sucesor inorden
            temp = self._nodo_minimo(nodo.derecho)
            nodo.id_bot = temp.id_bot
            nodo.chatbot = temp.chatbot
            nodo.derecho = self._eliminar_recursivo(nodo.derecho, temp.id_bot)

        if nodo is None:
            return nodo

        # 2. Actualizar altura
        nodo.altura = 1 + max(self._altura(nodo.izquierdo), self._altura(nodo.derecho))

        # 3. Obtener balance y rebalancear (4 casos)
        balance = self._balance(nodo)

        # Caso Izquierda-Izquierda
        if balance > 1 and self._balance(nodo.izquierdo) >= 0:
            return self._rotacion_derecha(nodo)
        # Caso Izquierda-Derecha
        if balance > 1 and self._balance(nodo.izquierdo) < 0:
            nodo.izquierdo = self._rotacion_izquierda(nodo.izquierdo)
            return self._rotacion_derecha(nodo)
        # Caso Derecha-Derecha
        if balance < -1 and self._balance(nodo.derecho) <= 0:
            return self._rotacion_izquierda(nodo)
        # Caso Derecha-Izquierda
        if balance < -1 and self._balance(nodo.derecho) > 0:
            nodo.derecho = self._rotacion_derecha(nodo.derecho)
            return self._rotacion_izquierda(nodo)

        return nodo
    
    # =========================================================================
# MÓDULO 3: MOTOR DE DECISIONES DE PROMPT - TDA ÁRBOL BINARIO
# =========================================================================

class NodoBinario:
    """Nodo para el árbol de decisiones. Puede contener una pregunta o un sufijo final."""
    def __init__(self, dato, es_hoja=False):
        self.dato = dato         # Pregunta (str) o Sufijo del prompt (str)
        self.es_hoja = es_hoja   # True si es el final del recorrido (sufijo)
        self.izquierdo = None    # Rama "Sí"
        self.derecho = None      # Rama "No"

class ArbolDecisiones:
    """TDA Árbol Binario Clásico para modificar el contexto del System Instruction."""
    def __init__(self):
        self.raiz = None

    def construir_arbol_por_defecto(self):
        """Pauta 10: Datos por defecto. Construye un árbol de personalidad básico."""
        # Nivel 0 (Raíz)
        self.raiz = NodoBinario("¿El usuario necesita una respuesta altamente técnica?", es_hoja=False)
        
        # Nivel 1
        nodo_si = NodoBinario("¿Es un estudiante aprendiendo?", es_hoja=False)
        nodo_no = NodoBinario("¿Necesita un tono amigable e informal?", es_hoja=False)
        
        self.raiz.izquierdo = nodo_si  # Respuestas "Sí" van a la izquierda
        self.raiz.derecho = nodo_no    # Respuestas "No" van a la derecha
        
        # Nivel 2 (Nodos Hoja -> Sufijos que se anexarán al prompt)
        nodo_si.izquierdo = NodoBinario("\n[Instrucción Adicional: Explica el código paso a paso de forma muy didáctica].", es_hoja=True)
        nodo_si.derecho = NodoBinario("\n[Instrucción Adicional: Responde como un ingeniero senior, usa terminología avanzada].", es_hoja=True)
        
        nodo_no.izquierdo = NodoBinario("\n[Instrucción Adicional: Responde de forma muy entusiasta, alegre y usando emojis].", es_hoja=True)
        nodo_no.derecho = NodoBinario("\n[Instrucción Adicional: Responde de forma corporativa, formal y directa].", es_hoja=True)

    def evaluar_contexto(self):
        """Recorre el árbol interactivamente para llegar a una decisión (hoja)."""
        if not self.raiz:
            return ""
            
        print("\n" + "-"*50)
        print(" 🧠 Evaluando Contexto Dinámico (Árbol Binario)")
        print("-"*50)
        
        actual = self.raiz
        while not actual.es_hoja:
            respuesta = input(f"   {actual.dato} (s/n): ").strip().lower()
            if respuesta == 's':
                actual = actual.izquierdo
            else:
                actual = actual.derecho
                
        print(f"   [*] Modificador seleccionado: {actual.dato.strip()}")
        print("-"*50)
        return actual.dato
    
    # =========================================================================
# MÓDULO 4: INDEXACIÓN MASIVA DE LOGS - TDA ÁRBOL B (B-TREE)
# =========================================================================

class NodoB:
    """Nodo del B-Tree. Puede almacenar múltiples claves y punteros a hijos."""
    def __init__(self, hoja=False):
        self.hoja = hoja
        self.claves = []  # Almacena tuplas: (timestamp, descripcion_del_error)
        self.hijos = []

class ArbolB:
    """Árbol B de grado mínimo t=2 (Cada nodo puede tener hasta 3 claves y 4 hijos)."""
    def __init__(self, grado_minimo=2):
        self.raiz = NodoB(True)
        self.t = grado_minimo 

    def insertar(self, timestamp, descripcion):
        """Inserta un nuevo registro log en el Árbol B."""
        clave = (timestamp, descripcion)
        raiz = self.raiz
        
        # Si el nodo raíz está lleno (2*t - 1 claves), el árbol crece en altura
        if len(raiz.claves) == (2 * self.t) - 1:
            nueva_raiz = NodoB()
            self.raiz = nueva_raiz
            nueva_raiz.hijos.append(raiz)
            self._dividir_hijo(nueva_raiz, 0)
            self._insertar_no_lleno(nueva_raiz, clave)
        else:
            self._insertar_no_lleno(raiz, clave)

    def _insertar_no_lleno(self, nodo, clave):
        i = len(nodo.claves) - 1
        if nodo.hoja:
            # Encontrar el espacio para la nueva clave y desplazar las demás
            nodo.claves.append(None)
            while i >= 0 and clave[0] < nodo.claves[i][0]:
                nodo.claves[i + 1] = nodo.claves[i]
                i -= 1
            nodo.claves[i + 1] = clave
        else:
            # Encontrar el hijo correcto para descender
            while i >= 0 and clave[0] < nodo.claves[i][0]:
                i -= 1
            i += 1
            if len(nodo.hijos[i].claves) == (2 * self.t) - 1:
                self._dividir_hijo(nodo, i)
                if clave[0] > nodo.claves[i][0]:
                    i += 1
            self._insertar_no_lleno(nodo.hijos[i], clave)

    def _dividir_hijo(self, nodo, i):
        """Divide un nodo lleno en dos nodos, subiendo la clave central al padre."""
        t = self.t
        hijo_lleno = nodo.hijos[i]
        nuevo_nodo = NodoB(hijo_lleno.hoja)
        
        # Subir clave central al padre
        nodo.claves.insert(i, hijo_lleno.claves[t - 1])
        nodo.hijos.insert(i + 1, nuevo_nodo)
        
        # Repartir claves al nuevo nodo
        nuevo_nodo.claves = hijo_lleno.claves[t:]
        hijo_lleno.claves = hijo_lleno.claves[:t - 1]
        
        # Si no es hoja, repartir también los punteros a los hijos
        if not hijo_lleno.hoja:
            nuevo_nodo.hijos = hijo_lleno.hijos[t:]
            hijo_lleno.hijos = hijo_lleno.hijos[:t]

    def buscar_rango(self, inicio, fin):
        """Busca y retorna todos los logs entre dos marcas de tiempo (O(log n))."""
        resultados = []
        self._buscar_rango_recursivo(self.raiz, inicio, fin, resultados)
        return resultados
    
    def _buscar_rango_recursivo(self, nodo, inicio, fin, resultados):
        i = 0
        # Avanzar hasta la primera clave que esté dentro del rango
        while i < len(nodo.claves) and nodo.claves[i][0] < inicio:
            i += 1

        # Explorar el hijo izquierdo antes de la primera clave válida
        if not nodo.hoja:
            self._buscar_rango_recursivo(nodo.hijos[i], inicio, fin, resultados)

        # Explorar claves y ramas derechas consecutivas
        while i < len(nodo.claves) and nodo.claves[i][0] <= fin:
            if inicio <= nodo.claves[i][0] <= fin:
                resultados.append(nodo.claves[i])
            if not nodo.hoja:
                self._buscar_rango_recursivo(nodo.hijos[i + 1], inicio, fin, resultados)
            i += 1
    

