# Ejercicio grupal de POO en Python: Sistema de biblioteca
# Integrantes y roles:
#   - Carlos Andres Colimba Botina: Coordinador
#   - Samuel Valencia Perez: Desarrollador de jerarquia
#   - Karol Gineth Garcia Amaya: Desarrolladora de la biblioteca y verificadora
#
# Mapa del archivo (ver README.md para la explicacion completa):
#   1. Material  -> molde general y abstracto (nadie presta "un material" a secas)
#   2. Libro, Revista, Dvd -> materiales concretos, cada uno con su regla de multa
#   3. Biblioteca -> el edificio: guarda materiales y anota quien tiene que
#   4. Pruebas    -> asserts que confirman que todo funciona

from abc import ABC, abstractmethod   # ABC = herramienta para crear clases abstractas
from datetime import date, timedelta  # date = una fecha; timedelta = una cantidad de dias
import re                             # re = expresiones regulares (validar formatos)


# =====================================================================
# 1. MATERIAL: la clase "padre" abstracta
# =====================================================================
# Metafora: "Material" es como decir "fruta". En la tienda nadie vende
# "una fruta" generica: vende manzanas, peras o mangos. Por eso Material
# es ABSTRACTA: sirve de molde comun, pero no se puede crear directamente.

class Material(ABC):
    """Superclase abstracta de todo el material de la biblioteca."""

    # Constantes de clase (en MAYUSCULAS): valores fijos compartidos.
    # El patron exige 3 letras, un guion y 3 digitos. Ejemplo: LIB-001
    PATRON_CODIGO = re.compile(r"[A-Z]{3}-\d{3}")
    DIAS_PRESTAMO = 0  # cada hijo (Libro, Revista, Dvd) pone su propio plazo

    def __init__(self, codigo, titulo, ejemplares=1):
        # __init__ es el "formulario de inscripcion": se ejecuta al crear el objeto.
        if ejemplares <= 0:
            raise ValueError("Debe haber al menos 1 ejemplar")  # raise = hacer sonar una alarma
        self.titulo = titulo    # atributo publico: cualquiera lo puede leer y cambiar
        self.codigo = codigo    # OJO: esto NO guarda directo, pasa por el setter de abajo (el portero)
        # Los dos guiones bajos (__) hacen el atributo PRIVADO:
        # desde fuera de la clase no se puede tocar con objeto.__total
        self.__total = ejemplares        # cuantos ejemplares tiene la biblioteca en total
        self.__disponibles = ejemplares  # cuantos estan en el estante ahora mismo

    # ---------- ENCAPSULAMIENTO del codigo ----------
    # @property convierte un metodo en una "ventanilla de consulta":
    # se usa como material.codigo (sin parentesis) pero por dentro es un metodo.
    @property
    def codigo(self):
        return self.__codigo

    # El setter es el "portero": cada vez que alguien hace material.codigo = algo,
    # pasa por aqui, se limpia y se revisa antes de guardarlo.
    @codigo.setter
    def codigo(self, valor):
        valor = valor.replace(" ", "").upper()       # " lib-001 " -> "LIB-001"
        if not self.PATRON_CODIGO.fullmatch(valor):  # fullmatch = TODO el texto debe cumplir el patron
            raise ValueError(f"Codigo invalido: {valor} (ej. LIB-001)")
        self.__codigo = valor

    # ---------- ENCAPSULAMIENTO de los ejemplares ----------
    # Propiedades SOLO DE LECTURA: tienen @property pero NO tienen setter.
    # Se puede ver el numero, pero si alguien intenta libro.disponibles = 9
    # Python lanza AttributeError. Como un marcador de estadio: lo ves, no lo cambias.
    @property
    def total(self):
        return self.__total

    @property
    def disponibles(self):
        return self.__disponibles

    # La UNICA forma de cambiar los disponibles es con estos dos metodos.
    # Asi nunca habra -1 ejemplares ni mas de los que existen.
    def prestar_ejemplar(self):
        if self.__disponibles == 0:
            raise RuntimeError(f"No hay ejemplares de {self.codigo}")
        self.__disponibles -= 1  # sale uno del estante

    def devolver_ejemplar(self):
        if self.__disponibles == self.__total:
            raise ValueError(f"Todos los ejemplares de {self.codigo} estan en la biblioteca")
        self.__disponibles += 1  # vuelve uno al estante

    # ---------- El CONTRATO que obliga a los hijos ----------
    # @abstractmethod dice: "todo hijo DEBE escribir este metodo".
    # Si un hijo no lo escribe, Python no deja crear objetos de ese hijo.
    # Tampoco deja crear un Material directo: lanza TypeError.
    @abstractmethod
    def calcular_multa(self, dias_retraso):
        """Cada subclase define su regla de multa."""

    # __repr__ define como se "ve" el objeto al imprimirlo.
    # type(self).__name__ da el nombre de la clase real: "Libro", "Revista"...
    def __repr__(self):
        return f"{type(self).__name__}(codigo='{self.codigo}', titulo='{self.titulo}')"


# =====================================================================
# 2. LOS HIJOS: Libro, Revista y Dvd  (HERENCIA)
# =====================================================================
# class Libro(Material) se lee: "Libro ES UN Material".
# Hereda todo lo del padre (codigo, titulo, ejemplares, prestar, devolver)
# y solo agrega lo que lo hace distinto: su dato extra y su regla de multa.
#
# super().__init__(...) = "papa, haz tu parte del papeleo" (validar codigo,
# guardar titulo y ejemplares). Luego el hijo agrega su dato propio.

class Libro(Material):
    DIAS_PRESTAMO = 14   # se presta por 2 semanas
    MULTA_DIA = 1000     # $1.000 por cada dia tarde...
    TOPE_MULTA = 20000   # ...pero nunca mas de $20.000

    def __init__(self, codigo, titulo, autor, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.autor = autor  # lo unico nuevo que trae Libro

    def calcular_multa(self, dias_retraso):
        # max(0, dias) convierte retrasos negativos en 0 (entrego antes = no paga)
        # min(..., TOPE) corta la multa en el tope
        # Ejemplo: 30 dias -> 30.000, pero el tope lo deja en 20.000
        return min(max(0, dias_retraso) * self.MULTA_DIA, self.TOPE_MULTA)


class Revista(Material):
    DIAS_PRESTAMO = 7   # se presta por 1 semana
    MULTA_DIA = 500     # $500 por dia tarde...
    DIAS_GRACIA = 2     # ...pero los primeros 2 dias tarde se perdonan

    def __init__(self, codigo, titulo, edicion, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.edicion = edicion

    def calcular_multa(self, dias_retraso):
        # Se restan los dias de gracia. Ejemplo: 5 dias tarde - 2 = 3 dias x $500 = $1.500
        # max(0, ...) evita multas negativas cuando el retraso es de 2 dias o menos
        return max(0, dias_retraso - self.DIAS_GRACIA) * self.MULTA_DIA


class Dvd(Material):
    DIAS_PRESTAMO = 3     # se presta por 3 dias
    RECARGO_FIJO = 3000   # si llega tarde, paga $3.000 fijos...
    MULTA_DIA = 2000      # ...mas $2.000 por cada dia tarde

    def __init__(self, codigo, titulo, minutos, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.minutos = minutos

    def calcular_multa(self, dias_retraso):
        if dias_retraso <= 0:  # llego a tiempo: no hay recargo
            return 0
        # Ejemplo: 4 dias tarde -> 3.000 + 4 x 2.000 = 11.000
        return self.RECARGO_FIJO + dias_retraso * self.MULTA_DIA


# =====================================================================
# 3. BIBLIOTECA: el edificio  (COMPOSICION)
# =====================================================================
# La Biblioteca NO es un Material: TIENE materiales adentro.
# Metafora: un carro TIENE motor, pero un carro no ES un motor.
# Por eso no hay herencia aqui, sino composicion (un objeto guarda otros).

class Biblioteca:
    """Tiene materiales y prestamos (composicion): no hereda de Material."""

    LIMITE_PRESTAMOS = 3  # un socio no puede tener mas de 3 cosas a la vez

    def __init__(self, nombre):
        self.nombre = nombre
        # Tres atributos PRIVADOS: nadie de afuera puede tocarlos directamente.
        self.__catalogo = {}   # el estante:     {"LIB-001": objeto_libro, ...}
        self.__prestamos = {}  # el cuaderno:    {("1001", "LIB-001"): fecha_del_prestamo, ...}
        self.__multas = 0      # la caja:        dinero recaudado en multas

    # Ventanillas de solo lectura: se consulta, no se modifica.
    @property
    def prestamos_activos(self):
        return len(self.__prestamos)  # cuantas lineas hay en el cuaderno

    @property
    def multas_recaudadas(self):
        return self.__multas

    def agregar_material(self, material):
        if material.codigo in self.__catalogo:
            raise ValueError(f"El codigo {material.codigo} ya existe")
        self.__catalogo[material.codigo] = material  # se pone en el estante

    def disponibles(self, codigo):
        return self.__buscar(codigo).disponibles

    def prestar(self, documento, codigo, fecha=None):
        # Si no mandan fecha, se usa la de hoy. (None or X) da X.
        fecha = fecha or date.today()

        # Las 4 validaciones EN EL ORDEN que pide la guia:
        material = self.__buscar(codigo)  # 1) KeyError si el codigo no existe

        if (documento, material.codigo) in self.__prestamos:  # 2) ya lo tiene
            raise ValueError(f"El socio {documento} ya tiene {material.codigo}")

        # 3) limite de prestamos. Cuenta cuantas lineas del cuaderno son de este socio:
        #    (doc == documento) da True o False, y sum() cuenta cada True como 1.
        if sum(doc == documento for doc, _ in self.__prestamos) >= self.LIMITE_PRESTAMOS:
            raise ValueError(f"El socio {documento} alcanzo el limite de prestamos")

        material.prestar_ejemplar()  # 4) RuntimeError si no hay ejemplares
        self.__prestamos[(documento, material.codigo)] = fecha  # se anota en el cuaderno
        # Se devuelve la fecha limite: fecha + plazo del material.
        # Aqui ya hay polimorfismo: DIAS_PRESTAMO vale 14, 7 o 3 segun el objeto.
        return fecha + timedelta(days=material.DIAS_PRESTAMO)

    def devolver(self, documento, codigo, fecha=None):
        fecha = fecha or date.today()
        clave = (documento, codigo.replace(" ", "").upper())  # la "linea" del cuaderno

        if clave not in self.__prestamos:
            raise KeyError(f"El socio {documento} no tiene prestado {clave[1]}")
        fecha_prestamo = self.__prestamos[clave]
        # Se revisa la fecha ANTES de tocar nada: si es invalida, el prestamo
        # sigue intacto (como revisar el billete antes de dar el cambio).
        if fecha < fecha_prestamo:
            raise ValueError("La devolucion no puede ser anterior al prestamo")

        material = self.__catalogo[clave[1]]
        # Retraso = dias que lo tuvo - dias que le daban.
        # Restar dos fechas da un timedelta; .days saca el numero de dias.
        dias_retraso = (fecha - fecha_prestamo).days - material.DIAS_PRESTAMO

        # POLIMORFISMO: la biblioteca NO pregunta "eres libro? eres revista?".
        # Solo dice "calcula tu multa" y cada objeto responde con SU regla.
        multa = material.calcular_multa(dias_retraso)

        material.devolver_ejemplar()   # vuelve al estante
        del self.__prestamos[clave]    # se tacha del cuaderno
        self.__multas += multa         # el dinero entra a la caja
        return multa

    # Metodo PRIVADO (empieza con __): solo lo usa la propia Biblioteca
    # para no repetir el mismo codigo de busqueda en varios lugares.
    def __buscar(self, codigo):
        codigo = codigo.replace(" ", "").upper()
        if codigo not in self.__catalogo:
            raise KeyError(f"El codigo {codigo} no existe en el catalogo")
        return self.__catalogo[codigo]

    # __str__ define el texto que sale con print(biblioteca)
    def __str__(self):
        return (f"Biblioteca {self.nombre}: {len(self.__catalogo)} materiales, "
                f"{self.prestamos_activos} prestamos activos, multas ${self.__multas:,}")


# =====================================================================
# 4. PRUEBAS DE ACEPTACION
# =====================================================================
# assert X  = "aseguro que X es verdad". Si es falso, el programa se detiene
# y muestra la linea que fallo. Si todos pasan, se imprime el mensaje final.

def lanza(excepcion, funcion, *args):
    """Devuelve True si funcion(*args) hace sonar la alarma 'excepcion'."""
    try:
        funcion(*args)        # intenta ejecutar
    except excepcion:
        return True           # salto la alarma esperada: bien
    return False              # no salto ninguna alarma: la prueba falla


# Este bloque solo corre al ejecutar "python3 biblioteca.py",
# no cuando otro archivo hace "import biblioteca".
if __name__ == "__main__":
    base = date(2026, 11, 2)

    # --- Encapsulamiento: codigo y ejemplares ---
    assert Libro("lib-003", "Prueba", "Autor").codigo == "LIB-003"  # se normaliza
    assert lanza(ValueError, Libro, "12", "X", "Y")  # codigo invalido
    assert lanza(ValueError, Libro, "LIB-004", "X", "Y", 0)  # sin ejemplares

    # --- Abstraccion ---
    assert lanza(TypeError, Material, "LIB-009", "X")  # no instanciable

    # --- Polimorfismo: multas por tipo ---
    libro = Libro("LIB-001", "Cien años de soledad", "García Márquez", 2)
    revista = Revista("REV-010", "National Geographic", 245)
    dvd = Dvd("DVD-005", "Cinema Paradiso", 124)

    assert (libro.calcular_multa(0), libro.calcular_multa(-3)) == (0, 0)
    assert libro.calcular_multa(10) == 10000
    assert libro.calcular_multa(30) == 20000  # tope
    assert revista.calcular_multa(2) == 0  # dias de gracia
    assert revista.calcular_multa(3) == 500
    assert revista.calcular_multa(10) == 4000
    assert dvd.calcular_multa(0) == 0
    assert dvd.calcular_multa(1) == 5000  # 3000 + 2000
    assert dvd.calcular_multa(4) == 11000

    # --- Ejemplares ---
    assert libro.disponibles == 2
    assert lanza(AttributeError, setattr, libro, "disponibles", 9)  # solo lectura
    assert lanza(ValueError, libro.devolver_ejemplar)  # ya estan todos

    # --- Biblioteca: flujo completo ---
    b = Biblioteca("Central")
    for m in (libro, revista, dvd, Libro("LIB-002", "Rayuela", "Cortázar")):
        b.agregar_material(m)
    assert lanza(ValueError, b.agregar_material, libro)  # codigo repetido

    assert b.prestar("1001", "LIB-001", base) == date(2026, 11, 16)  # 14 dias
    b.prestar("1002", "lib-001", base)
    assert b.disponibles("LIB-001") == 0
    assert lanza(RuntimeError, b.prestar, "1003", "LIB-001", base)  # sin ejemplares
    assert lanza(ValueError, b.prestar, "1001", "LIB-001", base)  # ya lo tiene
    assert lanza(KeyError, b.prestar, "1001", "XXX-999", base)  # no existe

    b.prestar("1001", "REV-010", base)
    b.prestar("1001", "DVD-005", base)
    assert b.prestamos_activos == 4
    assert lanza(ValueError, b.prestar, "1001", "LIB-002", base)  # limite de 3

    # Devolucion anterior al prestamo: error y el prestamo sigue activo
    assert lanza(ValueError, b.devolver, "1002", "LIB-001", date(2026, 11, 1))
    assert b.prestamos_activos == 4

    assert b.devolver("1001", "LIB-001", date(2026, 11, 26)) == 10000  # 10 dias tarde
    assert b.devolver("1001", "REV-010", date(2026, 11, 14)) == 1500  # 5 tarde, 2 de gracia
    assert b.devolver("1001", "DVD-005", date(2026, 11, 9)) == 11000  # 4 dias tarde
    assert b.devolver("1002", "LIB-001", date(2026, 11, 16)) == 0  # a tiempo

    assert lanza(KeyError, b.devolver, "9999", "LIB-001")
    assert b.prestamos_activos == 0
    assert b.multas_recaudadas == 22500
    assert b.disponibles("LIB-001") == 2

    # --- Encapsulamiento de la biblioteca ---
    assert lanza(AttributeError, setattr, b, "multas_recaudadas", 0)
    assert lanza(AttributeError, setattr, b, "prestamos_activos", 0)

    print(b)
    print("Todas las pruebas pasaron")
