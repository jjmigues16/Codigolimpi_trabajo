"""Excepciones personalizadas para el sistema de gestión de alquiler de películas."""


class VideoClubError(Exception):
    """Excepción base del sistema. Todas las demás heredan de esta clase."""


class PeliculaNoEncontradaError(VideoClubError):
    """Se lanza cuando no existe una película con el ID solicitado."""

    def __init__(self, pelicula_id: int) -> None:
        """Inicializa el error con el ID de la película no encontrada."""
        super().__init__(f"No se encontró ninguna película con ID {pelicula_id}.")
        self.pelicula_id = pelicula_id


class ClienteNoEncontradoError(VideoClubError):
    """Se lanza cuando no existe un cliente con el ID solicitado."""

    def __init__(self, cliente_id: int) -> None:
        """Inicializa el error con el ID del cliente no encontrado."""
        super().__init__(f"No se encontró ningún cliente con ID {cliente_id}.")
        self.cliente_id = cliente_id


class AlquilerNoEncontradoError(VideoClubError):
    """Se lanza cuando no existe un alquiler con el ID solicitado."""

    def __init__(self, alquiler_id: int) -> None:
        """Inicializa el error con el ID del alquiler no encontrado."""
        super().__init__(f"No se encontró ningún alquiler con ID {alquiler_id}.")
        self.alquiler_id = alquiler_id


class SinStockError(VideoClubError):
    """Se lanza cuando se intenta alquilar una película sin copias disponibles."""

    def __init__(self, titulo: str) -> None:
        """Inicializa el error con el título de la película sin stock."""
        super().__init__(
            f"No hay copias disponibles de '{titulo}'. Intenta más tarde."
        )
        self.titulo = titulo


class AlquilerYaDevueltoError(VideoClubError):
    """Se lanza cuando se intenta devolver un alquiler que ya fue devuelto."""

    def __init__(self, alquiler_id: int) -> None:
        """Inicializa el error con el ID del alquiler ya cerrado."""
        super().__init__(
            f"El alquiler #{alquiler_id} ya fue devuelto anteriormente."
        )
        self.alquiler_id = alquiler_id


class DatoInvalidoError(VideoClubError):
    """Se lanza cuando un campo recibe un valor con formato o rango inválido."""

    def __init__(self, campo: str, detalle: str) -> None:
        """Inicializa el error con el nombre del campo y la descripción del problema."""
        super().__init__(f"Dato inválido en '{campo}': {detalle}.")
        self.campo = campo
        self.detalle = detalle


class ClienteConAlquileresActivosError(VideoClubError):
    """Se lanza cuando se intenta eliminar un cliente con alquileres aún activos."""

    def __init__(self, cliente_id: int) -> None:
        """Inicializa el error indicando el cliente que tiene alquileres pendientes."""
        super().__init__(
            f"El cliente #{cliente_id} tiene alquileres activos. "
            "Devuelve todas las películas antes de eliminar el cliente."
        )
        self.cliente_id = cliente_id