"""Capa de persistencia del sistema de alquiler de películas.

Esta es la ÚNICA capa autorizada para leer y escribir el archivo JSON.
Toda serialización y deserialización de datos ocurre exclusivamente aquí.
"""

import json
from pathlib import Path

from videoclub.models import Alquiler, BaseDatos, Cliente, Pelicula

_RUTA_DEFAULT = Path(__file__).resolve().parents[3] / "data" / "database.json"


def _resolver_ruta(ruta: Path | None) -> Path:
    """Devuelve la ruta efectiva: la personalizada si se provee, o la predeterminada.

    Args:
        ruta: Ruta opcional provista por el llamador.

    Returns:
        La ruta resuelta al archivo JSON.
    """
    return ruta if ruta is not None else _RUTA_DEFAULT


def cargar_base_datos(ruta: Path | None = None) -> BaseDatos:
    """Lee y deserializa el archivo JSON en una instancia de BaseDatos.

    Si el archivo no existe aún (primera ejecución), retorna una BaseDatos vacía
    en lugar de lanzar un error.

    Args:
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        Una instancia de BaseDatos con todos los registros cargados.
    """
    archivo = _resolver_ruta(ruta)

    if not archivo.exists():
        return BaseDatos()

    with archivo.open("r", encoding="utf-8") as f:
        datos = json.load(f)

    return BaseDatos(
        peliculas=[Pelicula.from_dict(p) for p in datos.get("peliculas", [])],
        clientes=[Cliente.from_dict(c) for c in datos.get("clientes", [])],
        alquileres=[Alquiler.from_dict(a) for a in datos.get("alquileres", [])],
    )


def guardar_base_datos(db: BaseDatos, ruta: Path | None = None) -> None:
    """Serializa y persiste la BaseDatos completa en el archivo JSON.

    Crea el directorio data/ automáticamente si no existe.

    Args:
        db: La instancia de BaseDatos a guardar.
        ruta: Ruta personalizada al archivo JSON. Opcional.
    """
    archivo = _resolver_ruta(ruta)
    archivo.parent.mkdir(parents=True, exist_ok=True)

    datos = {
        "peliculas": [p.to_dict() for p in db.peliculas],
        "clientes": [c.to_dict() for c in db.clientes],
        "alquileres": [a.to_dict() for a in db.alquileres],
    }

    with archivo.open("w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def siguiente_id(registros: list) -> int:
    """Calcula el siguiente ID autoincremental para una colección de entidades.

    Args:
        registros: Lista de objetos que poseen el atributo id.

    Returns:
        El valor máximo de id actual más uno, o 1 si la lista está vacía.
    """
    if not registros:
        return 1
    return max(r.id for r in registros) + 1