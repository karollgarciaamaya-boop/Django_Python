# Ejercicio grupal de POO en Python: Sistema de biblioteca
# Integrantes y roles:
#   - Carlos Andres Colimba Botina: Coordinador
#   - Samuel Valencia Perez: Desarrollador de jerarquia
#   - Karol Gineth Garcia Amaya: Desarrolladora de la biblioteca y verificadora

from abc import ABC, abstractmethod
from datetime import date, timedelta
import re


class Material(ABC):
    """Superclase abstracta de todo el material de la biblioteca."""

    PATRON_CODIGO = re.compile(r"[A-Z]{3}-\d{3}")
    DIAS_PRESTAMO = 0  # cada subclase define su plazo

    def __init__(self, codigo, titulo, ejemplares=1):
        if ejemplares <= 0:
            raise ValueError("Debe haber al menos 1 ejemplar")
        self.titulo = titulo
        self.codigo = codigo  # pasa por el setter, que valida y normaliza
        self.__total = ejemplares
        self.__disponibles = ejemplares

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, valor):
        valor = valor.replace(" ", "").upper()
        if not self.PATRON_CODIGO.fullmatch(valor):
            raise ValueError(f"Codigo invalido: {valor} (ej. LIB-001)")
        self.__codigo = valor

    # Solo lectura: cambian unicamente con prestar_ejemplar() y devolver_ejemplar()
    @property
    def total(self):
        return self.__total

    @property
    def disponibles(self):
        return self.__disponibles

    def prestar_ejemplar(self):
        if self.__disponibles == 0:
            raise RuntimeError(f"No hay ejemplares de {self.codigo}")
        self.__disponibles -= 1

    def devolver_ejemplar(self):
        if self.__disponibles == self.__total:
            raise ValueError(f"Todos los ejemplares de {self.codigo} estan en la biblioteca")
        self.__disponibles += 1

    @abstractmethod
    def calcular_multa(self, dias_retraso):
        """Cada subclase define su regla de multa."""

    def __repr__(self):
        return f"{type(self).__name__}(codigo='{self.codigo}', titulo='{self.titulo}')"


class Libro(Material):
    DIAS_PRESTAMO = 14
    MULTA_DIA = 1000
    TOPE_MULTA = 20000

    def __init__(self, codigo, titulo, autor, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.autor = autor

    def calcular_multa(self, dias_retraso):
        return min(max(0, dias_retraso) * self.MULTA_DIA, self.TOPE_MULTA)


class Revista(Material):
    DIAS_PRESTAMO = 7
    MULTA_DIA = 500
    DIAS_GRACIA = 2

    def __init__(self, codigo, titulo, edicion, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.edicion = edicion

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso - self.DIAS_GRACIA) * self.MULTA_DIA


class Dvd(Material):
    DIAS_PRESTAMO = 3
    RECARGO_FIJO = 3000
    MULTA_DIA = 2000

    def __init__(self, codigo, titulo, minutos, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.minutos = minutos

    def calcular_multa(self, dias_retraso):
        if dias_retraso <= 0:
            return 0
        return self.RECARGO_FIJO + dias_retraso * self.MULTA_DIA


# Reto 1: tipo nuevo agregado sin modificar la clase Biblioteca
class Audiolibro(Material):
    DIAS_PRESTAMO = 10
    MULTA_DIA = 800  # sin tope

    def __init__(self, codigo, titulo, narrador, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.narrador = narrador

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso) * self.MULTA_DIA


class Biblioteca:
    """Contiene materiales y prestamos (composicion); no hereda de Material."""

    LIMITE_PRESTAMOS = 3

    def __init__(self, nombre):
        self.nombre = nombre
        self.__catalogo = {}   # {codigo: material}
        self.__prestamos = {}  # {(documento, codigo): fecha_prestamo}
        self.__multas = 0

    @property
    def prestamos_activos(self):
        return len(self.__prestamos)

    @property
    def multas_recaudadas(self):
        return self.__multas

    def agregar_material(self, material):
        if material.codigo in self.__catalogo:
            raise ValueError(f"El codigo {material.codigo} ya existe")
        self.__catalogo[material.codigo] = material

    def disponibles(self, codigo):
        return self.__buscar(codigo).disponibles

    def prestar(self, documento, codigo, fecha=None):
        fecha = fecha or date.today()

        # Validaciones en el orden exigido por el enunciado
        material = self.__buscar(codigo)  # KeyError si no existe

        if (documento, material.codigo) in self.__prestamos:
            raise ValueError(f"El socio {documento} ya tiene {material.codigo}")

        if sum(doc == documento for doc, _ in self.__prestamos) >= self.LIMITE_PRESTAMOS:
            raise ValueError(f"El socio {documento} alcanzo el limite de prestamos")

        material.prestar_ejemplar()  # RuntimeError si no hay ejemplares
        self.__prestamos[(documento, material.codigo)] = fecha
        return fecha + timedelta(days=material.DIAS_PRESTAMO)

    def devolver(self, documento, codigo, fecha=None):
        fecha = fecha or date.today()
        clave = (documento, codigo.replace(" ", "").upper())

        if clave not in self.__prestamos:
            raise KeyError(f"El socio {documento} no tiene prestado {clave[1]}")
        fecha_prestamo = self.__prestamos[clave]
        # Se valida antes de modificar el estado para que el prestamo siga activo
        if fecha < fecha_prestamo:
            raise ValueError("La devolucion no puede ser anterior al prestamo")

        material = self.__catalogo[clave[1]]
        dias_retraso = (fecha - fecha_prestamo).days - material.DIAS_PRESTAMO
        multa = material.calcular_multa(dias_retraso)  # polimorfismo

        material.devolver_ejemplar()
        del self.__prestamos[clave]
        self.__multas += multa
        return multa

    def __buscar(self, codigo):
        codigo = codigo.replace(" ", "").upper()
        if codigo not in self.__catalogo:
            raise KeyError(f"El codigo {codigo} no existe en el catalogo")
        return self.__catalogo[codigo]

    def __str__(self):
        return (f"Biblioteca {self.nombre}: {len(self.__catalogo)} materiales, "
                f"{self.prestamos_activos} prestamos activos, multas ${self.__multas:,}")


# ---------------------------------------------------------------------
# Pruebas de aceptacion
# ---------------------------------------------------------------------

def lanza(excepcion, funcion, *args):
    """Devuelve True si funcion(*args) lanza la excepcion indicada."""
    try:
        funcion(*args)
    except excepcion:
        return True
    return False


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

    # --- Reto 1: Audiolibro funciona sin modificar Biblioteca ---
    audio = Audiolibro("AUD-001", "El principito", "Narrador Ejemplo")
    assert audio.calcular_multa(0) == 0
    assert audio.calcular_multa(5) == 4000
    assert audio.calcular_multa(40) == 32000  # sin tope

    b.agregar_material(audio)
    assert b.prestar("2001", "AUD-001", base) == date(2026, 11, 12)  # 10 dias
    assert b.devolver("2001", "AUD-001", date(2026, 11, 15)) == 2400  # 3 dias tarde
    assert b.multas_recaudadas == 22500 + 2400

    print("Pruebas del reto Audiolibro pasaron")
