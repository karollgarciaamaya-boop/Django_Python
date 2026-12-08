# Sistema de biblioteca: mapa de estudio de POO

Guía para entender `biblioteca.py` desde cero. Léela en orden: cada sección se apoya en la anterior.

**Integrantes:** Carlos Andres Colimba Botina (coordinador), Samuel Valencia Perez (jerarquía), Karol Gineth Garcia Amaya (biblioteca y verificación).

```bash
python3 biblioteca.py
# Biblioteca Central: 4 materiales, 0 prestamos activos, multas $22,500
# Todas las pruebas pasaron
# Pruebas del reto Audiolibro pasaron
```

---

## 0. La idea en una frase

Una biblioteca presta **libros, revistas y DVD**. Cada uno se presta por un tiempo distinto y cobra una multa distinta si llega tarde. El programa lleva la cuenta de qué hay en el estante, quién tiene qué y cuánto se ha cobrado.

---

## 1. Lo básico: clase y objeto

| Concepto | Metáfora | En el código |
|---|---|---|
| **Clase** | El **molde** de galletas o el **plano** de una casa | `class Libro(Material):` |
| **Objeto** | La **galleta** hecha con ese molde, la casa ya construida | `libro = Libro("LIB-001", "Rayuela", "Cortázar")` |
| **Atributo** | Las **características** de esa galleta (sabor, tamaño) | `self.titulo`, `self.autor` |
| **Método** | Lo que el objeto **sabe hacer** | `libro.calcular_multa(10)` |
| `__init__` | El **formulario de inscripción** que se llena al nacer el objeto | `def __init__(self, codigo, titulo, ...)` |
| `self` | La palabra **"yo"**: el objeto hablando de sí mismo | `self.titulo = titulo` → "mi título es este" |

Con un molde (`Libro`) se pueden hacer muchas galletas (muchos libros distintos).

---

## 2. Mapa del archivo

```
biblioteca.py
│
├── 1. Material (ABSTRACTA)         ← el molde general: "fruta"
│      código, título, ejemplares
│      prestar_ejemplar(), devolver_ejemplar()
│      calcular_multa()  ← CONTRATO: cada hijo debe escribirlo
│
├── 2. Hijos (HERENCIA)              ← frutas concretas: manzana, pera, mango
│      ├── Libro    + autor    → 14 días, $1.000/día, tope $20.000
│      ├── Revista  + edicion  →  7 días, $500/día, 2 días de gracia
│      ├── Dvd      + minutos  →  3 días, $3.000 fijo + $2.000/día
│      └── Audiolibro + narrador → 10 días, $800/día sin tope (reto 1)
│
├── 3. Biblioteca (COMPOSICIÓN)      ← el edificio que TIENE materiales
│      __catalogo   = el estante
│      __prestamos  = el cuaderno de préstamos
│      __multas     = la caja registradora
│      prestar(), devolver(), agregar_material(), disponibles()
│
└── 4. Pruebas (assert)              ← el examen que confirma que todo sirve
```

Diagrama de clases:

```
              ┌─────────────────────────┐
              │   Material  (abstracta) │
              │─────────────────────────│
              │ - __codigo              │
              │ - __total               │
              │ - __disponibles         │
              │ + titulo                │
              │─────────────────────────│
              │ + prestar_ejemplar()    │
              │ + devolver_ejemplar()   │
              │ + calcular_multa() *    │  * abstracto
              └────────────▲────────────┘
                           │ "es un"  (herencia)
          ┌────────────────┼────────────────┐
     ┌────┴────┐      ┌────┴────┐      ┌────┴────┐
     │  Libro  │      │ Revista │      │   Dvd   │
     │ +autor  │      │+edicion │      │+minutos │
     └─────────┘      └─────────┘      └─────────┘

     ┌─────────────────────────┐
     │       Biblioteca        │ ◆──────── "tiene" muchos Material
     │─────────────────────────│          (composición)
     │ - __catalogo            │
     │ - __prestamos           │
     │ - __multas              │
     └─────────────────────────┘

  -  = privado      + = público
```

---

## 3. Los 4 pilares de la POO con metáforas

### 3.1 Abstracción: "nadie vende *una fruta*"

En el mercado no puedes pedir "una fruta" a secas: pides manzanas o mangos. "Fruta" es una **idea general**.

`Material` es igual: es la idea general. No existe "un material" suelto en la biblioteca; existen libros, revistas y DVD.

```python
class Material(ABC):          # ABC = Abstract Base Class (clase base abstracta)
    @abstractmethod
    def calcular_multa(self, dias_retraso):
        ...
```

- `ABC` marca la clase como abstracta.
- `@abstractmethod` es un **contrato**: "todo el que herede de mí **debe** escribir `calcular_multa`".
- Si intentas `Material("LIB-001", "X")`, Python responde con **`TypeError`**: no deja crear el molde general.

> **Para la sustentación:** "Material es abstracta porque es solo la idea común. Obliga a cada tipo a definir su multa, y si se intenta crear directamente sale `TypeError`."

---

### 3.2 Herencia: "es un"

Metáfora: un **hijo hereda** el apellido, los ojos y la casa de los padres, y además tiene cosas propias.

```python
class Libro(Material):        # se lee: "Libro ES UN Material"
    def __init__(self, codigo, titulo, autor, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)   # el padre hace su parte
        self.autor = autor                             # el hijo agrega lo suyo
```

- `Libro` recibe **gratis** todo lo de `Material`: código, título, ejemplares, `prestar_ejemplar()`, `devolver_ejemplar()`.
- `super().__init__(...)` = **"papá, haz tu parte del papeleo"**. El padre valida el código y guarda título y ejemplares; el hijo solo agrega `autor`.
- **Ventaja:** no se repite código. Validar el código se escribió **una sola vez** y sirve para los tres hijos.

Prueba rápida para saber si es herencia: ¿la frase "**X es un Y**" tiene sentido?
- "Un libro **es un** material" ✅ → herencia.
- "Una biblioteca **es un** material" ❌ → no es herencia (ver composición).

---

### 3.3 Polimorfismo: "el mismo botón, distinta respuesta"

Metáfora: el **control remoto universal**. Presionas "encender" y el televisor, el equipo de sonido y el aire acondicionado se encienden, **cada uno a su manera**. El control no necesita saber qué aparato es.

Otra metáfora: el **cajero** de la biblioteca le dice a cualquier material: *"¿cuánto debes?"*. Cada uno responde con su propia regla.

```python
# Dentro de Biblioteca.devolver():
multa = material.calcular_multa(dias_retraso)
```

Esta línea **no sabe** si `material` es libro, revista o DVD. No pregunta. Solo pide, y cada objeto responde:

| Objeto | Responde con | 4 días tarde |
|---|---|---|
| `Libro` | $1.000 × días, máximo $20.000 | $4.000 |
| `Revista` | $500 × (días − 2 de gracia) | $1.000 |
| `Dvd` | $3.000 + $2.000 × días | $11.000 |

❌ **Lo que NO se debe hacer** (y la guía lo prohíbe):

```python
if isinstance(material, Libro):
    multa = ...
elif isinstance(material, Revista):
    multa = ...
```

¿Por qué está mal? Si mañana llega un `Audiolibro`, habría que abrir `Biblioteca` y agregar otro `elif`. Con polimorfismo, **solo se crea la clase nueva** y `Biblioteca` no se toca. Así quedó en `biblioteca.py`:

```python
class Audiolibro(Material):
    DIAS_PRESTAMO = 10
    MULTA_DIA = 800  # sin tope

    def __init__(self, codigo, titulo, narrador, ejemplares=1):
        super().__init__(codigo, titulo, ejemplares)
        self.narrador = narrador

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso) * self.MULTA_DIA
# Biblioteca ya funciona con esto sin cambiarle una sola línea.
```

---

### 3.4 Encapsulamiento: "la vitrina y el portero"

Metáfora: la **caja fuerte de un banco**. Puedes **consultar tu saldo** por la ventanilla, pero no puedes entrar a la bóveda a cambiar el número. Solo el cajero mueve el dinero, siguiendo reglas.

En el código hay tres herramientas:

**a) Atributo privado (`__`)** → la bóveda

```python
self.__disponibles = ejemplares
```

Los dos guiones bajos lo esconden. Desde fuera, `libro.__disponibles` no funciona.

**b) `@property` sin setter** → la ventanilla de consulta (solo mirar)

```python
@property
def disponibles(self):
    return self.__disponibles
```

- `libro.disponibles` → ✅ devuelve 2 (se usa **sin paréntesis**, como si fuera un atributo).
- `libro.disponibles = 9` → ❌ `AttributeError`. Es como un **marcador de estadio**: lo ves, pero no lo cambias.

La única forma de cambiar los disponibles es con `prestar_ejemplar()` y `devolver_ejemplar()`, que **revisan las reglas** (no prestar si hay 0, no devolver si ya están todos). Así nunca habrá "−1 ejemplares".

**c) `@property` con setter** → el **portero** que revisa la cédula

```python
@codigo.setter
def codigo(self, valor):
    valor = valor.replace(" ", "").upper()          # limpia: " lib-001" → "LIB-001"
    if not self.PATRON_CODIGO.fullmatch(valor):     # revisa el formato
        raise ValueError(...)                       # no cumple: no entra
    self.__codigo = valor                           # cumple: se guarda
```

Cada vez que se hace `self.codigo = algo`, Python **pasa por el portero** automáticamente. Por eso `Libro("lib-003", ...)` termina con código `"LIB-003"` y `Libro("12", ...)` lanza `ValueError`.

| Símbolo | Significado | Metáfora |
|---|---|---|
| `nombre` | Público | Sala de la casa: entra cualquiera |
| `_nombre` | "Privado por favor" (solo convención) | Letrero de "No pasar": se puede, pero no se debe |
| `__nombre` | Privado real (Python le cambia el nombre) | Puerta con llave |

> **Pregunta trampa:** ¿es imposible acceder a `__disponibles`? **No.** Python lo renombra internamente a `_Material__disponibles`. Es una **cerradura**, no una bóveda imposible: protege de errores, no de alguien decidido a romperla.

---

### 3.5 Composición: "tiene un"

Metáfora: un **carro tiene motor**, pero un carro **no es** un motor.

La `Biblioteca` **tiene** materiales adentro (en su estante, `__catalogo`), pero **no es** un material. Por eso no hereda de `Material`: los guarda.

```python
self.__catalogo = {}   # el estante:   {"LIB-001": <objeto Libro>, ...}
self.__prestamos = {}  # el cuaderno:  {("1001", "LIB-001"): fecha, ...}
self.__multas = 0      # la caja registradora
```

| Relación | Pregunta | Ejemplo |
|---|---|---|
| Herencia | ¿"es un"? | Libro **es un** Material |
| Composición | ¿"tiene un"? | Biblioteca **tiene** Materiales |

---

## 4. Recorrido de un préstamo, paso a paso

Ejemplo de la guía: el socio `"1001"` se lleva la revista `REV-010` el **2 de noviembre** y la devuelve el **14 de noviembre**.

### Al prestar: `b.prestar("1001", "REV-010", date(2026, 11, 2))`

Son 4 filtros **en este orden** (como los controles de un aeropuerto):

```
1. ¿Existe el código en el catálogo?         No → KeyError
2. ¿El socio ya tiene ESTE material?          Sí → ValueError
3. ¿El socio ya tiene 3 préstamos?            Sí → ValueError
4. ¿Quedan ejemplares en el estante?          No → RuntimeError
   ✅ Pasó todo:
      - se saca un ejemplar del estante   (prestar_ejemplar)
      - se anota en el cuaderno           ("1001","REV-010") → 2 nov
      - se responde la fecha límite:      2 nov + 7 días = 9 nov
```

### Al devolver: `b.devolver("1001", "REV-010", date(2026, 11, 14))`

```
1. ¿Está anotado en el cuaderno?              No → KeyError
2. ¿La fecha es anterior al préstamo?         Sí → ValueError (y NO se toca nada)
3. Calcular el retraso:
      días que lo tuvo  = 14 nov − 2 nov = 12
      plazo de revista  = 7
      retraso           = 12 − 7 = 5 días
4. Pedir la multa (POLIMORFISMO):
      revista.calcular_multa(5) → (5 − 2 de gracia) × $500 = $1.500
5. Cerrar todo:
      - el ejemplar vuelve al estante     (devolver_ejemplar)
      - se tacha del cuaderno             (del)
      - $1.500 entran a la caja
```

**¿Por qué se revisa la fecha antes de cerrar?** Como el cajero que **revisa el billete antes de dar el cambio**: si el billete es falso y ya dio el cambio, perdió plata. Si la fecha está mal y ya se había devuelto el ejemplar y tachado el préstamo, el sistema quedaría con datos rotos.

---

## 5. Tabla de multas con ejemplos

`dias_retraso` = días que lo tuvo − plazo. Si es 0 o negativo, no hay multa.

| Material | Plazo | Regla | 0 días | 1 día | 3 días | 10 días | 30 días |
|---|---|---|---|---|---|---|---|
| Libro | 14 | $1.000/día, tope $20.000 | 0 | 1.000 | 3.000 | 10.000 | **20.000** (tope) |
| Revista | 7 | $500/día, 2 días gratis | 0 | 0 | 500 | 4.000 | 14.000 |
| Dvd | 3 | $3.000 + $2.000/día | 0 | 5.000 | 9.000 | 23.000 | 63.000 |

Cómo lee Python cada fórmula:

```python
# Libro: el menor entre (días × 1000) y 20000
min(max(0, dias) * 1000, 20000)

# Revista: restar los 2 días de gracia, sin bajar de 0
max(0, dias - 2) * 500

# Dvd: si no hay retraso, 0; si hay, fijo + por día
if dias <= 0: return 0
return 3000 + dias * 2000
```

`max(0, x)` = "si x es negativo, usa 0". `min(x, tope)` = "si x pasa el tope, usa el tope".

---

## 6. Las excepciones son alarmas

Una excepción es una **alarma** que detiene la operación y avisa qué salió mal. `raise` = hacer sonar la alarma.

| Alarma | Cuándo suena aquí | Metáfora |
|---|---|---|
| `KeyError` | Se busca algo que no existe (código o préstamo) | Buscar un libro en un estante vacío |
| `ValueError` | Un dato tiene un valor inválido (código mal escrito, 0 ejemplares, fecha al revés, límite) | El portero rechaza la cédula |
| `RuntimeError` | La operación no se puede hacer ahora (sin ejemplares) | Llegar a la panadería y ya no hay pan |
| `TypeError` | Crear un `Material` abstracto | Pedir "una fruta" genérica |
| `AttributeError` | Intentar cambiar una propiedad de solo lectura | Querer cambiar el marcador del estadio |

---

## 7. Glosario de sintaxis de Python usada

| Sintaxis | Qué hace | Ejemplo |
|---|---|---|
| `class A(B):` | A hereda de B | `class Libro(Material):` |
| `super().__init__(...)` | Llama al `__init__` del padre | |
| `@property` | Método que se usa como atributo (sin paréntesis) | `libro.disponibles` |
| `@x.setter` | Lo que pasa al hacer `obj.x = valor` | `codigo.setter` |
| `@abstractmethod` | Método que los hijos **deben** escribir | `calcular_multa` |
| `MAYUSCULAS = 7` | Constante: valor fijo con nombre (no "números sueltos") | `DIAS_PRESTAMO = 7` |
| `{}` | Diccionario: guarda pares clave → valor | `{"LIB-001": libro}` |
| `(a, b)` | Tupla: pareja fija; sirve como clave | `("1001", "LIB-001")` |
| `x in dic` | ¿Existe esa clave? | `codigo in self.__catalogo` |
| `del dic[k]` | Borra esa clave | `del self.__prestamos[clave]` |
| `fecha or date.today()` | Si `fecha` es `None`, usa hoy | |
| `fecha2 - fecha1` | Da un `timedelta`; `.days` da el número | `(14 nov − 2 nov).days = 12` |
| `fecha + timedelta(days=7)` | Suma días a una fecha | `2 nov + 7 = 9 nov` |
| `re.compile(r"[A-Z]{3}-\d{3}")` | Patrón: 3 letras mayúsculas, guion, 3 dígitos | `LIB-001` ✅, `LIB1` ❌ |
| `f"Hola {x}"` | Texto con variables adentro | |
| `sum(a == b for ...)` | Cuenta cuántas veces es verdad (`True` vale 1) | contar préstamos del socio |
| `__repr__` / `__str__` | Cómo se ve el objeto al imprimirlo | |
| `assert x` | "Aseguro que x es verdad"; si no, se detiene | pruebas |
| `if __name__ == "__main__":` | Solo corre al ejecutar el archivo directo | |

---

## 8. Respuestas a las preguntas de sustentación

1. **¿Por qué Material es abstracta?** Porque es solo la idea común; ningún material real es "material" a secas. Si se intenta crear, Python lanza `TypeError`.
2. **¿Dónde está el polimorfismo y qué ventaja trae?** En `devolver`, con `material.calcular_multa(...)`. Cada material responde con su regla. Para agregar un tipo nuevo solo se crea su clase; `Biblioteca` no se modifica.
3. **¿Por qué los disponibles no se modifican desde fuera?** Para que nadie deje datos imposibles (−1 o más que el total). Solo cambian con `prestar_ejemplar()` y `devolver_ejemplar()`, que validan.
4. **¿Diferencia entre `_atributo` y `__atributo`?** `_` es solo un aviso ("no lo toques"). `__` hace que Python lo renombre a `_Clase__atributo`. No es imposible acceder, pero evita accesos por error.
5. **¿Relación entre Biblioteca y Material?** Composición: la biblioteca **tiene** materiales. No hay herencia porque una biblioteca **no es** un material.
6. **¿Por qué en `devolver` se revisa la fecha primero?** Para no dejar el sistema a medias: si la fecha es inválida, el préstamo debe seguir activo y el ejemplar no debe volver al estante.
7. **¿Qué cambiaría con un if/elif en Biblioteca?** Cada tipo nuevo obligaría a editar `Biblioteca`, se rompería el polimorfismo y el código crecería y sería más fácil de dañar.
8. **¿Funciona un objeto que no hereda de Material pero tiene los mismos métodos?** Sí. Python solo llama a los métodos; no revisa de qué clase viene. Se llama **duck typing**: *"si camina como pato y hace cuac como pato, es un pato"*.

---

## 9. Cómo estudiar este archivo

1. Lee la **sección 3** de este README (los 4 pilares) hasta poder explicar cada metáfora con tus palabras.
2. Abre `biblioteca.py` y busca en el código cada pilar: `ABC`, `super()`, `calcular_multa`, `@property`, `__`.
3. Sigue con el dedo el **recorrido de la sección 4** dentro de `prestar` y `devolver`.
4. Ejecuta las pruebas. Luego **rompe algo a propósito** y mira qué `assert` falla:
   - cambia `TOPE_MULTA = 20000` por `15000`;
   - borra `max(0, ...)` en `Revista`;
   - mueve la revisión de fecha después de `devolver_ejemplar()`.
   Vuelve a dejarlo como estaba después de cada prueba.
5. Practica en la consola de Python:

   ```python
   from biblioteca import *
   from datetime import date
   b = Biblioteca("Prueba")
   b.agregar_material(Dvd("DVD-001", "Titanic", 195))
   b.prestar("123", "dvd-001", date(2026, 12, 1))    # → fecha límite: 4 dic
   b.devolver("123", "DVD-001", date(2026, 12, 6))   # → 2 días tarde = 7000
   print(b)
   ```

6. Reto: lee la clase `Audiolibro` en `biblioteca.py` y sus pruebas al final del archivo. Comprueba que `Biblioteca` no tuvo que cambiar.
