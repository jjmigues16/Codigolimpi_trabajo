"""Modelo de datos para la entidad Alquiler."""

from dataclasses import dataclass

from videoclub.exceptions import DatoInvalidoError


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

    def __post_init__(self) -> None:
        """Valida los campos al momento de crear la instancia."""
        self._validar_dias()
        self._validar_costo()

    def _validar_dias(self) -> None:
        """Verifica que los días estén en el rango permitido."""
        if not (1 <= self.dias_alquiler <= 30):
            raise DatoInvalidoError(
                "dias_alquiler", "debe estar entre 1 y 30 días"
            )

    def _validar_costo(self) -> None:
        """Verifica que el costo sea mayor que cero."""
        if self.costo_total <= 0:
            raise DatoInvalidoError("costo_total", "debe ser mayor que cero")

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