# Sistema de parqueadero — paso a paso

## Paso 1: imports

```python
from abc import ABC, abstractmethod
from datetime import datetime
from math import ceil
import re
```

| Import | Para qué sirve |
|---|---|
| `ABC` | Permite crear una clase **abstracta**, es decir, una clase de la que no se pueden crear objetos directamente. |
| `abstractmethod` | Marca un método que cada subclase **está obligada** a escribir (`calcular_cobro`). |
| `datetime` | Maneja fechas y horas, para la hora de entrada y la de salida. |
| `ceil` | Redondea **hacia arriba**: 61 minutos se cobran como 2 horas. |
| `re` | Expresiones regulares, para validar el formato de la placa. |

## Paso 2: clase `Vehiculo` y su `__init__` (TODO 1)

```python
class Vehiculo(ABC):
    """Superclase abstracta de todos los vehículos."""

    def __init__(self, placa, propietario):
        self.propietario = propietario
        self.placa = placa
```

- `class Vehiculo(ABC)`: al heredar de `ABC`, la clase pasa a ser abstracta. Solo sirve como molde para `Carro`, `Moto` y `Camion`.
- `__init__`: el constructor. Se ejecuta cada vez que se crea un vehículo.
- `self.propietario = propietario`: guarda el nombre del dueño. Es un atributo público porque no necesita validación.
- `self.placa = placa`: **no** guarda la placa directamente. Llama al *setter* `placa` (se crea en el paso 3), que la valida y la guarda en el atributo privado `__placa`.

## Paso 3: property y setter de `placa` (TODO 2 y 3)

```python
    @property
    def placa(self):
        return self.__placa

    @placa.setter
    def placa(self, valor):
        valor = valor.replace(" ", "").upper()
        if not re.fullmatch(r"[A-Z]{3}\d{2}[A-Z0-9]", valor):
            raise ValueError(f"Placa inválida: {valor}")
        self.__placa = valor
```

- `self.__placa`: el atributo **privado**. Los dos guiones bajos hacen que no se pueda leer ni cambiar fácilmente desde fuera de la clase.
- `@property`: permite **leer** la placa como si fuera un atributo (`carro.placa`), aunque por dentro se ejecuta un método.
- `@placa.setter`: se ejecuta cada vez que se **asigna** un valor (`self.placa = ...`). Es el filtro de validación.
- `valor.replace(" ", "").upper()`: quita los espacios y pasa a mayúsculas. Así `"abc 123"` queda `"ABC123"`.
- `re.fullmatch(...)`: revisa que **toda** la cadena cumpla el patrón:
  - `[A-Z]{3}` → 3 letras
  - `\d{2}` → 2 dígitos
  - `[A-Z0-9]` → 1 letra o dígito
- `raise ValueError`: si la placa no cumple, se lanza un error y el objeto **no se crea**.

## Pasos 4 a 15: código completo

El resto del código (TODO 4 a 15) está en `parqueadero.py`, con comentarios del tipo **"¿Qué pasa si...?"** en cada parte. Para correr las pruebas: `python3 parqueadero.py` → `Todas las pruebas pasaron`.

---

# Repaso para la sustentación (preguntas del PDF)

**1. ¿Por qué `Vehiculo` es abstracta? ¿Qué pasa si se intenta instanciarla?**
Porque un "vehículo genérico" no tiene tarifa: solo es el molde con lo común (placa, propietario). Como hereda de `ABC` y tiene `calcular_cobro` marcado con `@abstractmethod`, `Vehiculo("ABC123", "X")` lanza **TypeError**.

**2. ¿Dónde está el polimorfismo y qué ventaja trae?**
En `Parqueadero.retirar`: `vehiculo.calcular_cobro(horas)`. Python ejecuta la versión de Carro, Moto o Camion según el objeto. Ventaja: para agregar un tipo nuevo (ej. `Bicicleta`) solo se crea la clase con su `calcular_cobro`; **no se toca `Parqueadero`**.

**3. ¿Qué pasaría si `placa` fuera pública?**
Cualquiera podría hacer `carro.placa = "hola"` o guardarla en minúscula, sin validar. Habría placas inválidas y `retirar` no encontraría el vehículo.

**4. ¿Por qué `recaudo_total` no tiene setter?**
El dinero solo debe cambiar cuando un vehículo sale y paga (en `retirar`). Sin setter, `p.recaudo_total = 0` lanza **AttributeError**.

**5. ¿Diferencia entre `_atributo` y `__atributo`? ¿Es imposible acceder al segundo?**
- `_atributo`: privado **por convención** ("no lo toques"), pero se accede normal.
- `__atributo`: Python le cambia el nombre (*name mangling*) a `_Clase__atributo`. `carro.__placa` da AttributeError.
- **No es imposible**: `carro._Vehiculo__placa` sí funciona. Es una protección, no un candado total.

**6. ¿Por qué `Parqueadero` no hereda de `Vehiculo` ni al revés?**
Herencia = "**ES UN**" (un carro ES UN vehículo). Un parqueadero NO es un vehículo. La relación es "**TIENE**": el parqueadero tiene vehículos → **composición**.

**7. Si llega un objeto que no es vehículo pero tiene `placa` y `calcular_cobro`, ¿funciona?**
Sí, porque el parqueadero nunca pregunta el tipo, solo usa `.placa` y `.calcular_cobro()`. Se llama **duck typing**: "si camina como pato y hace cuac, es un pato".

**8. ¿Qué cambiaría si el cobro fuera un `if/elif` dentro de `retirar`?**
Se rompe el polimorfismo: cada tipo nuevo obliga a modificar `Parqueadero` (más errores, código más largo y acoplado). Además el ejercicio lo prohíbe explícitamente.

## Otros "¿qué pasa si...?" probables

| Pregunta | Respuesta |
|---|---|
| ¿Si quito `max(1, ...)` en `horas_a_cobrar`? | Una estadía de 0 minutos costaría $0. |
| ¿Si uso `round` en vez de `ceil`? | 61 min daría 1 h en vez de 2; el parqueadero cobra fracción como hora completa. |
| ¿Si uso `re.match` en vez de `re.fullmatch`? | `"ABC1234"` pasaría, porque `match` solo revisa el inicio. |
| ¿Si una subclase no llama `super().__init__()`? | No se guardan placa ni propietario → AttributeError al usarlas. |
| ¿Si una subclase no implementa `calcular_cobro`? | Queda abstracta → TypeError al crearla. |
| ¿Si invierto el orden duplicado/lleno en `ingresar`? | Meter un carro repetido con el parqueadero lleno daría RuntimeError en vez de ValueError → falla la prueba. |
| ¿Si saco el vehículo antes de validar la hora de salida? | Con hora inválida, el vehículo desaparecería sin pagar. |
| ¿Si `vehiculos_dentro` devuelve el diccionario interno? | Código externo podría borrar o meter vehículos sin pasar por `ingresar`/`retirar`. Por eso devuelve una **copia** en lista. |
| ¿Por qué `cupos_disponibles` se calcula y no se guarda? | Así nunca queda desfasado: siempre es capacidad − vehículos dentro. |
| ¿Para qué `if __name__ == "__main__"`? | Las pruebas corren solo al ejecutar el archivo, no al importarlo. |
| ¿Qué es `@staticmethod`? | Método que no usa `self`; se llama desde la clase: `Vehiculo.horas_a_cobrar(61)`. |
| ¿Qué hace `divmod(30, 24)`? | Devuelve `(1, 6)`: 1 día completo y 6 horas sobrantes. |
