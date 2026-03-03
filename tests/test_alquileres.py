"""Pruebas unitarias para los servicios de alquileres."""

import pytest
from datetime import date
from pathlib import Path

from videoclub.exceptions import (
    AlquilerNoEncontradoError,
    AlquilerYaDevueltoError,
    ClienteNoEncontradoError,
    DatoInvalidoError,
    PeliculaNoEncontradaError,
    SinStockError,
)
from videoclub.services import (
    agregar_pelicula,
    buscar_alquiler,
    buscar_pelicula,
    crear_alquiler,
    devolver_pelicula,
    historial_cliente,
    listar_alquileres,
    registrar_cliente,
)


def _setup(db_path: Path, stock: int = 2):
    """Registra un cliente y una película de prueba."""
    cliente = registrar_cliente(
        nombre="Carlos Mora", telefono="3105556677",
        email="carlos@x.com", ruta=db_path,
    )
    pelicula = agregar_pelicula(
        titulo="Inception", genero="thriller", anio=2010,
        director="Nolan", stock=stock, precio_por_dia=6000, ruta=db_path,
    )
    return cliente, pelicula


def test_crear_alquiler_calcula_costo(db_path: Path) -> None:
    """Debe calcular el costo total como precio_por_dia × días."""
    cliente, pelicula = _setup(db_path)

    alquiler = crear_alquiler(cliente.id, pelicula.id, dias=3, ruta=db_path)

    assert alquiler.costo_total == 18_000
    assert alquiler.dias_alquiler == 3
    assert alquiler.devuelto is False


def test_crear_alquiler_descuenta_stock(db_path: Path) -> None:
    """Debe reducir en 1 el stock disponible al alquilar."""
    cliente, pelicula = _setup(db_path, stock=2)

    crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    p = buscar_pelicula(pelicula.id, ruta=db_path)
    assert p.stock_disponible == 1
    assert p.stock_total == 2


def test_devolver_pelicula_repone_stock(db_path: Path) -> None:
    """Debe incrementar el stock disponible al registrar una devolución."""
    cliente, pelicula = _setup(db_path, stock=1)
    alquiler = crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    devolver_pelicula(alquiler.id, ruta=db_path)

    p = buscar_pelicula(pelicula.id, ruta=db_path)
    assert p.stock_disponible == 1


def test_devolver_pelicula_registra_fecha(db_path: Path) -> None:
    """Debe guardar la fecha real de devolución y marcar devuelto como True."""
    cliente, pelicula = _setup(db_path)
    alquiler = crear_alquiler(cliente.id, pelicula.id, dias=5, ruta=db_path)

    devuelto = devolver_pelicula(alquiler.id, ruta=db_path)

    assert devuelto.devuelto is True
    assert devuelto.fecha_devolucion_real == date.today().isoformat()


def test_historial_cliente(db_path: Path) -> None:
    """Debe retornar todos los alquileres del cliente."""
    cliente, pelicula = _setup(db_path, stock=5)
    a1 = crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)
    a2 = crear_alquiler(cliente.id, pelicula.id, dias=2, ruta=db_path)
    devolver_pelicula(a1.id, ruta=db_path)

    historial = historial_cliente(cliente.id, ruta=db_path)

    assert len(historial) == 2
    ids = {a.id for a in historial}
    assert a1.id in ids and a2.id in ids


def test_listar_solo_alquileres_activos(db_path: Path) -> None:
    """Al usar solo_activos=True debe omitir los alquileres ya devueltos."""
    cliente, pelicula = _setup(db_path, stock=5)
    a1 = crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)
    crear_alquiler(cliente.id, pelicula.id, dias=2, ruta=db_path)
    devolver_pelicula(a1.id, ruta=db_path)

    activos = listar_alquileres(solo_activos=True, ruta=db_path)

    assert len(activos) == 1
    assert activos[0].devuelto is False


def test_crear_alquiler_sin_stock(db_path: Path) -> None:
    """Debe lanzar SinStockError si todas las copias están alquiladas."""
    cliente, pelicula = _setup(db_path, stock=1)
    crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    with pytest.raises(SinStockError) as excinfo:
        crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    assert "Inception" in str(excinfo.value)


def test_devolver_alquiler_ya_devuelto(db_path: Path) -> None:
    """Debe lanzar AlquilerYaDevueltoError al intentar devolver dos veces."""
    cliente, pelicula = _setup(db_path)
    alquiler = crear_alquiler(cliente.id, pelicula.id, dias=2, ruta=db_path)
    devolver_pelicula(alquiler.id, ruta=db_path)

    with pytest.raises(AlquilerYaDevueltoError) as excinfo:
        devolver_pelicula(alquiler.id, ruta=db_path)

    assert excinfo.value.alquiler_id == alquiler.id


def test_crear_alquiler_dias_invalidos(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si los días superan el máximo permitido."""
    cliente, pelicula = _setup(db_path)

    with pytest.raises(DatoInvalidoError) as excinfo:
        crear_alquiler(cliente.id, pelicula.id, dias=31, ruta=db_path)

    assert excinfo.value.campo == "dias"


def test_crear_alquiler_cliente_inexistente(db_path: Path) -> None:
    """Debe lanzar ClienteNoEncontradoError si el cliente no existe."""
    _, pelicula = _setup(db_path)

    with pytest.raises(ClienteNoEncontradoError):
        crear_alquiler(999, pelicula.id, dias=1, ruta=db_path)


def test_crear_alquiler_pelicula_inexistente(db_path: Path) -> None:
    """Debe lanzar PeliculaNoEncontradaError si la película no existe."""
    cliente, _ = _setup(db_path)

    with pytest.raises(PeliculaNoEncontradaError):
        crear_alquiler(cliente.id, 999, dias=1, ruta=db_path)


def test_buscar_alquiler_inexistente(db_path: Path) -> None:
    """Debe lanzar AlquilerNoEncontradoError al buscar un ID que no existe."""
    with pytest.raises(AlquilerNoEncontradoError) as excinfo:
        buscar_alquiler(999, ruta=db_path)

    assert excinfo.value.alquiler_id == 999


def test_crear_alquiler_un_dia(db_path: Path) -> None:
    """Debe permitir crear un alquiler de exactamente 1 día (mínimo permitido)."""
    cliente, pelicula = _setup(db_path)

    alquiler = crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    assert alquiler.dias_alquiler == 1
    assert alquiler.costo_total == 6000


def test_stock_exacto_multiples_alquileres(db_path: Path) -> None:
    """Con stock=2 el tercero debe fallar con SinStockError."""
    cliente, pelicula = _setup(db_path, stock=2)

    crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)
    crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)

    p = buscar_pelicula(pelicula.id, ruta=db_path)
    assert p.stock_disponible == 0

    with pytest.raises(SinStockError):
        crear_alquiler(cliente.id, pelicula.id, dias=1, ruta=db_path)