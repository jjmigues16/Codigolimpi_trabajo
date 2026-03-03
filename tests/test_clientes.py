"""Pruebas unitarias para los servicios de clientes."""

import pytest
from pathlib import Path

from videoclub.exceptions import (
    ClienteConAlquileresActivosError,
    ClienteNoEncontradoError,
    DatoInvalidoError,
)
from videoclub.services import (
    actualizar_cliente,
    buscar_cliente,
    crear_alquiler,
    eliminar_cliente,
    listar_clientes,
    registrar_cliente,
    agregar_pelicula,
)


def _cliente_valido(db_path: Path, nombre: str = "Ana García"):
    """Registra un cliente con datos válidos y retorna la instancia creada."""
    return registrar_cliente(
        nombre=nombre, telefono="3001234567",
        email="ana@email.com", ruta=db_path,
    )


def _pelicula_con_stock(db_path: Path):
    """Registra una película de prueba con stock disponible."""
    return agregar_pelicula(
        titulo="Interstellar", genero="ciencia ficcion", anio=2014,
        director="Nolan", stock=5, precio_por_dia=4000, ruta=db_path,
    )


def test_registrar_cliente_exitoso(db_path: Path) -> None:
    """Debe crear el cliente con los datos correctos y asignarle ID 1."""
    cliente = _cliente_valido(db_path)

    assert cliente.id == 1
    assert cliente.nombre == "Ana García"
    assert cliente.telefono == "3001234567"
    assert cliente.email == "ana@email.com"
    assert cliente.activo is True


def test_actualizar_cliente_exitoso(db_path: Path) -> None:
    """Debe actualizar solo el nombre sin modificar los demás campos."""
    cliente = _cliente_valido(db_path)

    actualizado = actualizar_cliente(cliente.id, nombre="Ana López", ruta=db_path)

    assert actualizado.nombre == "Ana López"
    assert actualizado.telefono == "3001234567"
    assert actualizado.email == "ana@email.com"


def test_listar_clientes_orden_alfabetico(db_path: Path) -> None:
    """Debe retornar los clientes ordenados alfabéticamente por nombre."""
    registrar_cliente("Carlos", "3009991111", "carlos@x.com", ruta=db_path)
    registrar_cliente("Ana", "3009992222", "ana@x.com", ruta=db_path)
    registrar_cliente("Beatriz", "3009993333", "bea@x.com", ruta=db_path)

    clientes = listar_clientes(ruta=db_path)

    assert [c.nombre for c in clientes] == ["Ana", "Beatriz", "Carlos"]


def test_eliminar_cliente_sin_alquileres(db_path: Path) -> None:
    """Debe eliminar el cliente correctamente si no tiene alquileres activos."""
    cliente = _cliente_valido(db_path)

    eliminar_cliente(cliente.id, ruta=db_path)

    assert listar_clientes(ruta=db_path) == []


def test_registrar_cliente_email_invalido(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el email no tiene formato válido."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        registrar_cliente(
            nombre="Luis", telefono="3001234567",
            email="no-es-un-email", ruta=db_path,
        )

    assert excinfo.value.campo == "email"


def test_registrar_cliente_telefono_invalido(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el teléfono contiene letras."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        registrar_cliente(
            nombre="Luis", telefono="ABCD-EFGH",
            email="luis@x.com", ruta=db_path,
        )

    assert excinfo.value.campo == "telefono"


def test_buscar_cliente_no_existente(db_path: Path) -> None:
    """Debe lanzar ClienteNoEncontradoError al buscar un ID que no existe."""
    with pytest.raises(ClienteNoEncontradoError) as excinfo:
        buscar_cliente(404, ruta=db_path)

    assert excinfo.value.cliente_id == 404


def test_eliminar_cliente_con_alquileres_activos(db_path: Path) -> None:
    """Debe lanzar ClienteConAlquileresActivosError si tiene alquileres sin devolver."""
    cliente = _cliente_valido(db_path)
    pelicula = _pelicula_con_stock(db_path)
    crear_alquiler(cliente.id, pelicula.id, dias=2, ruta=db_path)

    with pytest.raises(ClienteConAlquileresActivosError) as excinfo:
        eliminar_cliente(cliente.id, ruta=db_path)

    assert excinfo.value.cliente_id == cliente.id


def test_registrar_cliente_nombre_con_espacios(db_path: Path) -> None:
    """Debe limpiar los espacios del nombre antes de guardar."""
    cliente = registrar_cliente(
        nombre="   María Pérez   ", telefono="3001234567",
        email="maria@x.com", ruta=db_path,
    )

    assert cliente.nombre == "María Pérez"


def test_registrar_cliente_nombre_vacio(db_path: Path) -> None:
    """Debe lanzar DatoInvalidoError si el nombre está vacío."""
    with pytest.raises(DatoInvalidoError) as excinfo:
        registrar_cliente(
            nombre="     ", telefono="3001234567",
            email="test@x.com", ruta=db_path,
        )

    assert excinfo.value.campo == "nombre"