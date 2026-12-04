# Integrantes: (nombres y roles)
#   - Coordinador:
#   - Desarrollador de jerarquía:
#   - Desarrollador del parqueadero:
#   - Verificador:

# =============================================================================
# SISTEMA DE PARQUEADERO
# Conceptos de POO que se aplican:
#   HERENCIA        -> Carro, Moto y Camion heredan de Vehiculo.
#   POLIMORFISMO    -> cada vehículo tiene su propio calcular_cobro(); el
#                      parqueadero lo llama sin preguntar de qué tipo es.
#   ENCAPSULAMIENTO -> atributos privados (__placa, __capacidad, ...) que solo
#                      se leen con @property y solo se cambian con métodos.
#   COMPOSICIÓN     -> el Parqueadero TIENE vehículos (no ES un vehículo).
# =============================================================================

from abc import ABC, abstractmethod  # para crear la clase abstracta
from datetime import datetime        # horas de entrada y salida
from math import ceil                # redondear hacia ARRIBA (61 min -> 2 h)
import re                            # expresiones regulares (validar placa)


# Patrón de placa: 3 letras + 2 dígitos + 1 letra o dígito  (ABC123, XYZ45A)
# Se guarda como constante para no tener "números/textos sueltos" en el código.
PATRON_PLACA = r"[A-Z]{3}\d{2}[A-Z0-9]"

MINUTOS_POR_HORA = 60
HORAS_POR_DIA = 24


def normalizar_placa(placa):
    """Quita espacios y pasa a mayúsculas: ' abc 123 ' -> 'ABC123'.

    Se usa en dos sitios (setter de placa y Parqueadero.retirar), por eso
    está en una función: así no se repite el código.
    """
    return placa.replace(" ", "").upper()


# =============================================================================
# SUPERCLASE ABSTRACTA
# =============================================================================
class Vehiculo(ABC):
    """Superclase abstracta de todos los vehículos.

    Hereda de ABC -> es ABSTRACTA: no se pueden crear objetos Vehiculo(...),
    solo de sus subclases (Carro, Moto, Camion).

    ¿Qué pasa si hago Vehiculo("ABC123", "Ana")?
        -> TypeError: Can't instantiate abstract class Vehiculo...
           porque tiene un método abstracto (calcular_cobro) sin implementar.
    ¿Por qué es abstracta?
        -> Porque "un vehículo genérico" no tiene tarifa; no tiene sentido
           cobrarle. Solo sirve como MOLDE con lo común: placa y propietario.
    """

    # TODO 1 -------------------------------------------------------------------
    def __init__(self, placa, propietario):
        self.propietario = propietario  # público: no necesita validación
        # OJO: esto NO guarda directo. Como 'placa' es una property, esta
        # línea llama al SETTER de abajo, que valida y guarda en __placa.
        # ¿Qué pasa si la placa es inválida? -> el setter lanza ValueError
        # y el objeto NO se crea.
        self.placa = placa

    # TODO 2: property (getter) -----------------------------------------------
    @property
    def placa(self):
        """Permite LEER la placa como atributo: carro.placa -> 'ABC123'."""
        return self.__placa

    # TODO 3: setter ----------------------------------------------------------
    @placa.setter
    def placa(self, valor):
        """Se ejecuta en cada asignación: self.placa = ... / carro.placa = ...

        ¿Qué pasa si hago carro.placa = "xyz 45a"?
            -> pasa por aquí, se normaliza a 'XYZ45A' y se acepta.
        ¿Qué pasa si hago carro.placa = "12"?
            -> ValueError. La placa anterior se conserva (no se toca __placa).
        ¿Qué pasaría si placa fuera pública (sin property)?
            -> cualquiera podría poner carro.placa = "hola" o "abc123" en
               minúscula; el parqueadero no la encontraría al retirar y habría
               datos basura. El setter es el "portero" que lo impide.
        """
        valor = normalizar_placa(valor)
        # fullmatch exige que TODA la cadena cumpla el patrón.
        # (con re.match, "ABC1234" pasaría porque solo revisa el inicio)
        if not re.fullmatch(PATRON_PLACA, valor):
            raise ValueError(
                f"Placa inválida: '{valor}'. Formato: 3 letras + 2 dígitos "
                f"+ 1 letra o dígito (ej. ABC123)"
            )
        # Doble guion bajo -> "name mangling": Python lo guarda realmente como
        # self._Vehiculo__placa. Desde fuera, carro.__placa da AttributeError.
        # ¿Es imposible acceder? NO: carro._Vehiculo__placa sí funciona.
        # Es una protección por convención/dificultad, no absoluta.
        # (_placa con UN guion = "privado por convención", sin mangling)
        self.__placa = valor

    # TODO 4 -------------------------------------------------------------------
    @staticmethod
    def horas_a_cobrar(minutos):
        """Convierte minutos en horas a cobrar: redondea arriba, mínimo 1.

        @staticmethod: no usa self ni la clase; es una utilidad. Se puede
        llamar como Vehiculo.horas_a_cobrar(61) sin crear objetos.

            0 min  -> ceil(0)    = 0 -> max(1, 0) = 1 h   (mínimo 1 hora)
            60 min -> ceil(1.0)  = 1 h
            61 min -> ceil(1.01) = 2 h  (cualquier fracción se cobra completa)
            190min -> ceil(3.16) = 4 h
        ¿Qué pasa si no pongo max(1, ...)?
            -> un vehículo que entra y sale en 0 minutos pagaría $0.
        """
        return max(1, ceil(minutos / MINUTOS_POR_HORA))

    # TODO 5 -------------------------------------------------------------------
    @staticmethod
    def cobro_con_tope(horas, tarifa, tope):
        """Cobra 'tope' por cada 24 h completas; el resto a 'tarifa' sin
        pasarse del tope.

        divmod(30, 24) -> (1, 6): 1 día completo y 6 horas sueltas.
        Carro 30 h: 1 * 30000 + min(6 * 4000, 30000) = 30000 + 24000 = 54000
        Moto 8 h:   0 * 12000 + min(8 * 2000, 12000) = min(16000, 12000) = 12000
        Moto 24 h:  divmod(24, 24) = (1, 0) -> 12000 + min(0, 12000) = 12000

        Está en la superclase para que Carro y Moto la REUTILICEN
        (sin código duplicado). Camion no la usa porque no tiene tope.
        """
        dias, horas_restantes = divmod(horas, HORAS_POR_DIA)
        return dias * tope + min(horas_restantes * tarifa, tope)

    @abstractmethod
    def calcular_cobro(self, horas):
        """Cada subclase define su regla de cobro. (POLIMORFISMO)

        @abstractmethod obliga a cada subclase a escribir este método.
        ¿Qué pasa si una subclase NO lo implementa?
            -> esa subclase también queda abstracta y al crearla da TypeError.
        """

    # TODO 6 -------------------------------------------------------------------
    def __repr__(self):
        """Representación del objeto: Carro(placa='ABC123', propietario='Ana').

        type(self).__name__ da el nombre de la clase REAL del objeto
        (Carro, Moto o Camion), así este único método sirve para las tres.
        ¿Para qué sirve? -> cuando haces print(carro) o ves una lista de
        vehículos, sale algo legible en vez de <__main__.Carro object at 0x...>
        """
        return (f"{type(self).__name__}(placa='{self.placa}', "
                f"propietario='{self.propietario}')")


# =============================================================================
# SUBCLASES (HERENCIA + POLIMORFISMO)
# Cada una hereda placa, propietario, horas_a_cobrar, cobro_con_tope y
# __repr__, y solo escribe LO QUE LA HACE DIFERENTE: su calcular_cobro.
# Las tarifas son constantes de clase (MAYÚSCULAS) en vez de números sueltos.
# =============================================================================

# TODO 7 -----------------------------------------------------------------------
class Carro(Vehiculo):
    """$4.000 por hora, tope de $30.000 por cada 24 horas."""

    TARIFA_HORA = 4000
    TOPE_DIARIO = 30000

    def __init__(self, placa, propietario):
        # super() = la clase padre (Vehiculo). Reutilizamos su __init__
        # para no repetir la validación de la placa.
        # ¿Qué pasa si no llamo a super().__init__()?
        #   -> no se guardarían placa ni propietario; carro.placa daría
        #      AttributeError.
        super().__init__(placa, propietario)

    def calcular_cobro(self, horas):
        # self.TARIFA_HORA busca la constante en la clase del objeto.
        return self.cobro_con_tope(horas, self.TARIFA_HORA, self.TOPE_DIARIO)


# TODO 8 -----------------------------------------------------------------------
class Moto(Vehiculo):
    """$2.000 por hora, tope de $12.000 por cada 24 horas."""

    TARIFA_HORA = 2000
    TOPE_DIARIO = 12000

    def __init__(self, placa, propietario):
        super().__init__(placa, propietario)

    def calcular_cobro(self, horas):
        # Mismo método que Carro, distintas constantes -> distinto resultado.
        return self.cobro_con_tope(horas, self.TARIFA_HORA, self.TOPE_DIARIO)


# TODO 9 -----------------------------------------------------------------------
class Camion(Vehiculo):
    """$8.000 por hora + recargo fijo de $5.000 por ingreso, SIN tope."""

    TARIFA_HORA = 8000
    RECARGO_INGRESO = 5000

    def __init__(self, placa, propietario):
        super().__init__(placa, propietario)

    def calcular_cobro(self, horas):
        # 2 h  -> 2 * 8000 + 5000  = 21000
        # 30 h -> 30 * 8000 + 5000 = 245000 (no hay tope)
        return horas * self.TARIFA_HORA + self.RECARGO_INGRESO


# =============================================================================
# PARQUEADERO (COMPOSICIÓN + ENCAPSULAMIENTO)
# ¿Por qué no hereda de Vehiculo (ni al revés)?
#   -> Herencia es "ES UN": un carro ES UN vehículo. Pero un parqueadero NO
#      ES un vehículo. La relación es "TIENE": el parqueadero TIENE vehículos
#      dentro. Eso se llama COMPOSICIÓN.
# =============================================================================
class Parqueadero:
    def __init__(self, nombre, capacidad):
        self.nombre = nombre  # público: no afecta la lógica
        # TODO 10: atributos PRIVADOS ------------------------------------------
        self.__capacidad = capacidad
        # Diccionario {placa: (vehiculo, hora_ingreso)}.
        # ¿Por qué diccionario y no lista? -> buscar por placa es directo
        # (placa in dict) y no permite placas repetidas como claves.
        self.__vehiculos = {}
        self.__recaudo = 0

    # TODO 11 ------------------------------------------------------------------
    @property
    def cupos_disponibles(self):
        """Solo lectura: se CALCULA, no se guarda. Así nunca queda desfasado.

        ¿Qué pasa si hago p.cupos_disponibles = 99?
            -> AttributeError: la property no tiene setter.
        """
        return self.__capacidad - len(self.__vehiculos)

    # TODO 12 ------------------------------------------------------------------
    @property
    def recaudo_total(self):
        """Solo lectura.

        ¿Por qué no tiene setter?
            -> El dinero solo debe cambiar cuando un vehículo sale y paga
               (en retirar()). Si tuviera setter, alguien podría hacer
               p.recaudo_total = 0 y "borrar" la plata. p.recaudo_total = 0
               da AttributeError.
        """
        return self.__recaudo

    # TODO 13 ------------------------------------------------------------------
    @property
    def vehiculos_dentro(self):
        """Solo lectura: devuelve una LISTA NUEVA (copia) de los vehículos.

        ¿Qué pasa si alguien hace p.vehiculos_dentro.clear()?
            -> borra la copia, NO el diccionario interno. El parqueadero
               sigue igual. Si devolviéramos self.__vehiculos directamente,
               el código externo sí podría modificarlo.
        """
        return [vehiculo for vehiculo, _ in self.__vehiculos.values()]

    # TODO 14 ------------------------------------------------------------------
    def ingresar(self, vehiculo, ingreso=None):
        """Registra la entrada de un vehículo.

        ingreso=None -> si no se pasa hora, se usa la hora actual.
        (las pruebas pasan una hora fija para que el resultado sea predecible)
        """
        ingreso = ingreso or datetime.now()

        # Primero se revisa el duplicado y luego el cupo.
        # ¿Por qué ese orden? -> en la prueba el parqueadero está LLENO y se
        # intenta meter otra vez el mismo carro. El error correcto es
        # "ya está dentro" (ValueError), no "lleno". Si se invierte el
        # orden, saldría RuntimeError y la prueba falla.
        # ¿Qué pasa si la placa ya está dentro? -> ValueError
        if vehiculo.placa in self.__vehiculos:
            raise ValueError(f"La placa {vehiculo.placa} ya está dentro")
        # ¿Qué pasa si está lleno? -> RuntimeError y no se registra
        if self.cupos_disponibles == 0:
            raise RuntimeError(f"El parqueadero {self.nombre} está lleno")

        self.__vehiculos[vehiculo.placa] = (vehiculo, ingreso)

    # TODO 15 ------------------------------------------------------------------
    def retirar(self, placa, salida=None):
        """Registra la salida, cobra y devuelve el valor a pagar.

        AQUÍ ESTÁ EL POLIMORFISMO: no hay isinstance, type() ni if/elif por
        tipo. Solo se llama vehiculo.calcular_cobro(horas) y Python ejecuta
        la versión de Carro, Moto o Camion según el objeto real.
        """
        salida = salida or datetime.now()
        # "abc123" debe encontrar "ABC123" (así se guardó).
        placa = normalizar_placa(placa)

        # ¿Qué pasa si la placa no está? -> KeyError
        if placa not in self.__vehiculos:
            raise KeyError(f"La placa {placa} no está en el parqueadero")

        vehiculo, ingreso = self.__vehiculos[placa]

        # ¿Qué pasa si la salida es antes del ingreso? -> ValueError.
        # Se valida ANTES de sacar el vehículo, así si hay error el
        # vehículo sigue dentro (la prueba lo comprueba).
        if salida < ingreso:
            raise ValueError("La hora de salida es anterior a la de ingreso")

        # restar dos datetime da un timedelta; total_seconds()/60 = minutos
        minutos = (salida - ingreso).total_seconds() / MINUTOS_POR_HORA
        horas = Vehiculo.horas_a_cobrar(minutos)
        cobro = vehiculo.calcular_cobro(horas)  # <-- POLIMORFISMO

        del self.__vehiculos[placa]  # sale -> libera el cupo
        self.__recaudo += cobro
        return cobro


# =============================================================================
# PRUEBAS DE ACEPTACIÓN
# if __name__ == "__main__": las pruebas solo corren si ejecuto este archivo
# directamente (python parqueadero.py), no si otro archivo lo importa.
# =============================================================================
def lanza(excepcion, funcion, *args):
    """Devuelve True si funcion(*args) lanza la excepción esperada."""
    try:
        funcion(*args)
    except excepcion:
        return True
    return False


if __name__ == "__main__":
    base = datetime(2026, 11, 20, 8, 0)

    # --- Encapsulamiento y validación de placa ---
    carro = Carro("abc123", "Ana")
    assert carro.placa == "ABC123"              # se normaliza a mayúsculas
    assert lanza(ValueError, Carro, "12", "X")  # placa inválida
    assert lanza(ValueError, Moto, "ABCD12", "X")  # formato incorrecto

    # --- Abstracción ---
    assert lanza(TypeError, Vehiculo, "ABC123", "X")  # no se puede instanciar

    # --- Tiempo a cobrar ---
    assert Vehiculo.horas_a_cobrar(0) == 1
    assert Vehiculo.horas_a_cobrar(60) == 1
    assert Vehiculo.horas_a_cobrar(61) == 2

    # --- Polimorfismo: reglas de cobro por tipo ---
    assert Moto("AAA11A", "X").calcular_cobro(3) == 6000
    assert Moto("AAA11A", "X").calcular_cobro(8) == 12000   # tope diario
    assert Moto("AAA11A", "X").calcular_cobro(24) == 12000
    assert carro.calcular_cobro(4) == 16000
    assert carro.calcular_cobro(30) == 54000                # 30000 + 6 h
    assert Camion("TRK789", "X").calcular_cobro(2) == 21000   # 16000 + 5000
    assert Camion("TRK789", "X").calcular_cobro(30) == 245000  # sin tope

    # --- Parqueadero: flujo completo ---
    p = Parqueadero("Central", 3)
    moto = Moto("XYZ45A", "Luis")
    camion = Camion("TRK789", "Marta")

    p.ingresar(carro, base)
    p.ingresar(moto, base)
    p.ingresar(camion, base)
    assert p.cupos_disponibles == 0
    assert len(p.vehiculos_dentro) == 3
    assert lanza(RuntimeError, p.ingresar, Carro("QWE111", "Pedro"), base)  # lleno
    assert lanza(ValueError, p.ingresar, carro, base)  # duplicado

    assert p.retirar("abc123", datetime(2026, 11, 20, 11, 10)) == 16000  # 190 min -> 4 h
    assert p.retirar("XYZ45A", datetime(2026, 11, 20, 13, 0)) == 10000   # 5 h
    assert lanza(ValueError, p.retirar, "TRK789", datetime(2026, 11, 20, 7, 0))
    assert len(p.vehiculdos_dentro) == 1  # el camión sigue dentro
    assert p.retirar("TRK789", datetime(2026, 11, 20, 10, 0)) == 21000   # 2 h

    assert lanza(KeyError, p.retirar, "ZZZ999")
    assert p.recaudo_total == 47000
    assert p.cupos_disponibles == 3

    # --- Encapsulamiento del parqueadero ---
    assert lanza(AttributeError, setattr, p, "recaudo_total", 0)
    assert lanza(AttributeError, setattr, p, "cupos_disponibles", 99)

    print("Todas las pruebas pasaron")
 