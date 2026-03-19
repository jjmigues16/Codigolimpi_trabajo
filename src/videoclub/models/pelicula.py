"""Modelo de datos para la entidad Película."""

from dataclasses import dataclass
from datetime import date

from videoclub.exceptions import DatoInvalidoError

GENEROS_VALIDOS = {
    "accion", "aventura", "comedia", "drama", "terror",
    "ciencia ficcion", "romance", "animacion", "documental", "thriller",
}
ANIO_MINIMO = 1888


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

    def __post_init__(self) -> None:
        """Valida los campos al momento de crear la instancia."""
        self._validar_titulo()
        self._validar_genero()
        self._validar_anio()
        self._validar_director()
        self._validar_stock()
        self._validar_precio()

    def _validar_titulo(self) -> None:
        """Verifica que el título no esté vacío."""
        if not self.titulo.strip():
            raise DatoInvalidoError("titulo", "el valor no puede estar vacío")

    def _validar_genero(self) -> None:
        """Verifica que el género sea válido."""
        if self.genero.lower() not in GENEROS_VALIDOS:
            raise DatoInvalidoError(
                "genero",
                f"debe ser uno de: {', '.join(sorted(GENEROS_VALIDOS))}",
            )

    def _validar_anio(self) -> None:
        """Verifica que el año esté en el rango permitido."""
        anio_actual = date.today().year
        if not (ANIO_MINIMO <= self.anio <= anio_actual):
            raise DatoInvalidoError(
                "anio", f"debe estar entre {ANIO_MINIMO} y {anio_actual}"
            )

    def _validar_director(self) -> None:
        """Verifica que el director no esté vacío."""
        if not self.director.strip():
            raise DatoInvalidoError("director", "el valor no puede estar vacío")

    def _validar_stock(self) -> None:
        """Verifica que el stock sea al menos 1."""
        if self.stock_total < 1:
            raise DatoInvalidoError("stock_total", "debe ser al menos 1 copia")

    def _validar_precio(self) -> None:
        """Verifica que el precio sea mayor que cero."""
        if self.precio_por_dia <= 0:
            raise DatoInvalidoError("precio_por_dia", "debe ser mayor que cero")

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