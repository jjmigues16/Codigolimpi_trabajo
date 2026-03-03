"""Modelos de datos del sistema de alquiler de películas.

Define las entidades del dominio usando dataclasses puras.
No contiene lógica de negocio; solo estructura y serialización de datos.
"""

from dataclasses import dataclass, field


@dataclass
class Pelicula:
    """Representa una película disponible en el videoclub.

    Attributes:
        id: Identificador único de la película.
        titulo: Título completo de la película.
        genero: Género cinematográfico (acción, comedia, drama, etc.).
        anio: Año de estreno de la película.
        director: Nombre del director de la película.
        stock_total: Total de copias físicas que posee el videoclub.
        stock_disponible: Copias actualmente disponibles para alquilar.
        precio_por_dia: Precio en pesos colombianos por día de alquiler.
    """

    id: int
    titulo: str
    genero: str
    anio: int
    director: str
    stock_total: int
    stock_disponible: int
    precio_por_dia: float

    def to_dict(self) -> dict:
        """Serializa la película a un diccionario compatible con JSON."""
        return {
            "id": self.id,
            "titulo": self.titulo,
            "genero": self.genero,
            "anio": self.anio,
            "director": self.director,
            "stock_total": self.stock_total,
            "stock_disponible": self.stock_disponible,
            "precio_por_dia": self.precio_por_dia,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Pelicula":
        """Crea una instancia de Pelicula a partir de un diccionario."""
        return cls(
            id=data["id"],
            titulo=data["titulo"],
            genero=data["genero"],
            anio=data["anio"],
            director=data["director"],
            stock_total=data["stock_total"],
            stock_disponible=data["stock_disponible"],
            precio_por_dia=data["precio_por_dia"],
        )


@dataclass
class Cliente:
    """Representa a un cliente registrado en el videoclub.

    Attributes:
        id: Identificador único del cliente.
        nombre: Nombre completo del cliente.
        telefono: Número de teléfono de contacto.
        email: Dirección de correo electrónico.
        activo: Indica si el cliente tiene cuenta activa en el sistema.
    """

    id: int
    nombre: str
    telefono: str
    email: str
    activo: bool = True

    def to_dict(self) -> dict:
        """Serializa el cliente a un diccionario compatible con JSON."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "email": self.email,
            "activo": self.activo,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cliente":
        """Crea una instancia de Cliente a partir de un diccionario."""
        return cls(
            id=data["id"],
            nombre=data["nombre"],
            telefono=data["telefono"],
            email=data["email"],
            activo=data.get("activo", True),
        )


@dataclass
class Alquiler:
    """Representa una transacción de alquiler de una película.

    Attributes:
        id: Identificador único del alquiler.
        cliente_id: ID del cliente que realiza el alquiler.
        pelicula_id: ID de la película alquilada.
        fecha_inicio: Fecha de inicio del alquiler (formato 'YYYY-MM-DD').
        fecha_devolucion_esperada: Fecha en que debe devolverse la película.
        fecha_devolucion_real: Fecha real de devolución (None si aún está activo).
        dias_alquiler: Número de días pactados para el alquiler.
        costo_total: Costo calculado del alquiler en pesos colombianos.
        devuelto: Indica si la película ya fue devuelta.
    """

    id: int
    cliente_id: int
    pelicula_id: int
    fecha_inicio: str
    fecha_devolucion_esperada: str
    dias_alquiler: int
    costo_total: float
    devuelto: bool = False
    fecha_devolucion_real: str | None = None

    def to_dict(self) -> dict:
        """Serializa el alquiler a un diccionario compatible con JSON."""
        return {
            "id": self.id,
            "cliente_id": self.cliente_id,
            "pelicula_id": self.pelicula_id,
            "fecha_inicio": self.fecha_inicio,
            "fecha_devolucion_esperada": self.fecha_devolucion_esperada,
            "dias_alquiler": self.dias_alquiler,
            "costo_total": self.costo_total,
            "devuelto": self.devuelto,
            "fecha_devolucion_real": self.fecha_devolucion_real,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Alquiler":
        """Crea una instancia de Alquiler a partir de un diccionario."""
        return cls(
            id=data["id"],
            cliente_id=data["cliente_id"],
            pelicula_id=data["pelicula_id"],
            fecha_inicio=data["fecha_inicio"],
            fecha_devolucion_esperada=data["fecha_devolucion_esperada"],
            dias_alquiler=data["dias_alquiler"],
            costo_total=data["costo_total"],
            devuelto=data.get("devuelto", False),
            fecha_devolucion_real=data.get("fecha_devolucion_real"),
        )


@dataclass
class BaseDatos:
    """Contenedor raíz que agrupa todas las entidades del sistema.

    Attributes:
        peliculas: Lista de todas las películas registradas.
        clientes: Lista de todos los clientes registrados.
        alquileres: Lista de todas las transacciones de alquiler.
    """

    peliculas: list[Pelicula] = field(default_factory=list)
    clientes: list[Cliente] = field(default_factory=list)
    alquileres: list[Alquiler] = field(default_factory=list)