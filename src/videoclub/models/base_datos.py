"""Modelo contenedor raíz que agrupa todas las entidades del sistema."""

from dataclasses import dataclass, field

from videoclub.models.alquiler import Alquiler
from videoclub.models.cliente import Cliente
from videoclub.models.pelicula import Pelicula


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