"""Pruebas unitarias para los servicios de películas."""

import pytest
from pathlib import Path

from videoclub.exceptions import DatoInvalidoError, PeliculaNoEncontradaError
from videoclub.services import (
    agregar_pelicula,
    actualizar_pelicula,
    buscar_pelicula,
    eliminar_pelicula,
    listar_peliculas,
)


def _pelicula_valida(db_path: Path, titulo: str = "Matrix", stock: int = 3):
    """Registra una película con datos válidos y retorna la instancia creada."""
    return agregar_pelicula(
        titulo=titulo,
        genero="ciencia ficcion",
        anio=1999,
        director="Wachowski",
        stock=stock,
        precio_por_dia=5000,
        ruta=db_path,
    )


def test_agregar_pelicula_exitoso(db_path: Path) -> None:
    """Debe crear la película con los datos correctos y asignarle ID 1."""
    pelicula = _pelicula_valida(db_path)

    assert pelicula.id == 1
    assert pelicula.titulo == "Matrix"
    assert pelicula.genero == "ciencia ficcion"
    assert pelicula.stock_total == 3
    assert pelicula.stock_disponible == 3
    assert pelicula.precio_por_dia == 5000


def test_listar_peliculas_orden_alfabetico(db_path: Path) -> None:
    """Debe retornar las películas ordenadas por título."""
    _pelicula_valida(db_path, titulo="Titanic")
    _pelicula_valida(db_path, titulo="Avatar")
    _pelicula_valida(db_path, titulo="Matrix")

    peliculas = listar_peliculas(ruta=db_path)

    assert [p.titulo for p in peliculas] == ["Avatar", "Matrix", "Titanic"]


def test_buscar_pelicula_existente(db_path: Path) -> None:
    """Debe retornar la película correcta al buscar por su ID."""
    creada = _pelicula_valida(db_path)

    encontrada = buscar_pelicula(creada.id, ruta=db_path)

    assert encontrada.id == creada.id
    assert encontrada.titulo == creada.titulo


def test_actualizar_precio_pelicula(db_path: Path) -> None:
    """Debe actualizar solo el precio sin modificar los demás campos."""
    pelicula = _pelicula_valida(db_path)

    actualizada = actualizar_pelicula(pelicula.id, precio_por_dia=8000, ruta=db_path)

    assert actualizada.precio_por_dia == 8000
    assert actualizada.titulo == "Matrix"
    assert actualizada.director == "Wachowski"


def test_eliminar_pelicula_sin_alquileres(db_path: Path) -> None:
    """Debe eliminar la película del catálogo cuando no tiene alquileres activos."""
    pelicula = _pelicula_valida(db_path)

    eliminar_pelicula(pelicula.id, ruta=db_path)

    assert listar_peliculas(ruta=db_path) == []


def test_ids_autoincrementales(db_path: Path) -> None:
    """Cada nueva película debe recibir un ID único y creciente."""
    p1 = _pelicula_valida(db_path, titulo="A")
    p2 = _pelicula_valida(db_path, titulo="B")
    p3 = _pelicula_valida(db_path, titulo="C")

    assert p1.id == 1
    assert p2.id == 2
    assert p3.id == 3


def test_agregar_pelicula_stock_minimo(db_path: Path) -> None:
    """Debe permitir registrar una película con exactamente 1 copia."""
    pelicula = _pelicula_valida(db_path, stock=1)

    assert pelicula.stock_total == 1
    assert pelicula.stock_disponible == 1


def test_agregar_pelicula_genero_invalido(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el género no está en la lista permitida."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        agregar_pelicula(
            titulo="Test", genero="musica", anio=2000,
            director="Alguien", stock=2, precio_por_dia=3000, ruta=db_path,
        )

    assert excinfo.value.campo == "genero"


def test_agregar_pelicula_stock_cero(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el stock es cero."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        agregar_pelicula(
            titulo="Test", genero="drama", anio=2000,
            director="Alguien", stock=0, precio_por_dia=3000, ruta=db_path,
        )

    assert excinfo.value.campo == "stock"


def test_buscar_pelicula_no_existente(db_path: Path) -> None:
    """Debe lanzar PeliculaNoEncontradaError al buscar un ID que no existe."""
    with pytest.raises(PeliculaNoEncontradaError) as excinfo:
        buscar_pelicula(999, ruta=db_path)

    assert excinfo.value.pelicula_id == 999


def test_agregar_pelicula_precio_negativo(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el precio por día es negativo."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        agregar_pelicula(
            titulo="Test", genero="drama", anio=2000,
            director="Alguien", stock=2, precio_por_dia=-100, ruta=db_path,
        )

    assert excinfo.value.campo == "precio_por_dia"


def test_actualizar_pelicula_no_existente(db_path: Path) -> None:
    """Debe lanzar PeliculaNoEncontradaError al actualizar un ID inexistente."""
    with pytest.raises(PeliculaNoEncontradaError):
        actualizar_pelicula(999, titulo="Nuevo Titulo", ruta=db_path)