"""Capa de servicios: lógica de negocio del sistema de alquiler de películas.

Aquí reside toda la inteligencia del sistema: validaciones, reglas de negocio
y coordinación entre los modelos y la capa de almacenamiento.
Ninguna otra capa puede leer o escribir datos directamente.
"""

import re
from datetime import date, timedelta
from pathlib import Path

from videoclub.exceptions import (
    AlquilerNoEncontradoError,
    AlquilerYaDevueltoError,
    ClienteConAlquileresActivosError,
    ClienteNoEncontradoError,
    DatoInvalidoError,
    PeliculaNoEncontradaError,
    SinStockError,
)
from videoclub.models import Alquiler, Cliente, Pelicula
from videoclub.storage import cargar_base_datos, guardar_base_datos, siguiente_id

GENEROS_VALIDOS = {
    "accion", "aventura", "comedia", "drama", "terror",
    "ciencia ficcion", "romance", "animacion", "documental", "thriller",
}
ANIO_MINIMO = 1888
DIAS_MINIMOS_ALQUILER = 1
DIAS_MAXIMOS_ALQUILER = 30


def _validar_email(email: str) -> None:
    """Verifica que el email tenga un formato RFC básico válido."""
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", email):
        raise DatoInvalidoError("email", f"'{email}' no tiene un formato válido")


def _validar_telefono(telefono: str) -> None:
    """Verifica que el teléfono contenga entre 7 y 15 dígitos."""
    if not re.match(r"^\+?\d{7,15}$", telefono):
        raise DatoInvalidoError(
            "telefono", "debe tener entre 7 y 15 dígitos (puede iniciar con '+')"
        )


def _validar_no_vacio(valor: str, campo: str) -> None:
    """Verifica que una cadena no esté vacía tras eliminar espacios."""
    if not valor.strip():
        raise DatoInvalidoError(campo, "el valor no puede estar vacío")


def _validar_genero(genero: str) -> None:
    """Verifica que el género pertenezca a los géneros válidos."""
    if genero.lower() not in GENEROS_VALIDOS:
        raise DatoInvalidoError(
            "genero",
            f"debe ser uno de: {', '.join(sorted(GENEROS_VALIDOS))}",
        )


def _validar_anio(anio: int) -> None:
    """Verifica que el año esté en el rango permitido."""
    anio_actual = date.today().year
    if not (ANIO_MINIMO <= anio <= anio_actual):
        raise DatoInvalidoError(
            "anio", f"debe estar entre {ANIO_MINIMO} y {anio_actual}"
        )


def _validar_stock(stock: int) -> None:
    """Verifica que el stock sea al menos 1."""
    if stock < 1:
        raise DatoInvalidoError("stock", "debe ser al menos 1 copia")


def _validar_precio(precio: float) -> None:
    """Verifica que el precio sea mayor que cero."""
    if precio <= 0:
        raise DatoInvalidoError("precio_por_dia", "debe ser mayor que cero")


def _validar_dias(dias: int) -> None:
    """Verifica que los días estén en el rango permitido."""
    if not (DIAS_MINIMOS_ALQUILER <= dias <= DIAS_MAXIMOS_ALQUILER):
        raise DatoInvalidoError(
            "dias",
            f"debe estar entre {DIAS_MINIMOS_ALQUILER} y {DIAS_MAXIMOS_ALQUILER}",
        )


def _buscar_cliente_o_error(db, cliente_id: int) -> Cliente:
    """Busca un cliente en la db o lanza error."""
    cliente = next((c for c in db.clientes if c.id == cliente_id), None)
    if cliente is None:
        raise ClienteNoEncontradoError(cliente_id)
    return cliente


def _buscar_pelicula_o_error(db, pelicula_id: int) -> Pelicula:
    """Busca una película en la db o lanza error."""
    pelicula = next((p for p in db.peliculas if p.id == pelicula_id), None)
    if pelicula is None:
        raise PeliculaNoEncontradaError(pelicula_id)
    return pelicula


def _buscar_alquiler_o_error(db, alquiler_id: int) -> Alquiler:
    """Busca un alquiler en la db o lanza error."""
    alquiler = next((a for a in db.alquileres if a.id == alquiler_id), None)
    if alquiler is None:
        raise AlquilerNoEncontradoError(alquiler_id)
    return alquiler


def _verificar_stock_disponible(pelicula: Pelicula) -> None:
    """Lanza error si la película no tiene stock disponible."""
    if pelicula.stock_disponible < 1:
        raise SinStockError(pelicula.titulo)


def _registrar_devolucion(alquiler: Alquiler, db) -> None:
    """Marca el alquiler como devuelto y repone el stock."""
    if alquiler.devuelto:
        raise AlquilerYaDevueltoError(alquiler.id)
    for pelicula in db.peliculas:
        if pelicula.id == alquiler.pelicula_id:
            pelicula.stock_disponible += 1
            break
    alquiler.devuelto = True
    alquiler.fecha_devolucion_real = date.today().isoformat()


def _verificar_sin_alquileres_activos_pelicula(db, pelicula_id: int) -> None:
    """Lanza error si la película tiene alquileres activos."""
    alquileres_activos = [
        a for a in db.alquileres
        if a.pelicula_id == pelicula_id and not a.devuelto
    ]
    if alquileres_activos:
        raise DatoInvalidoError(
            "pelicula_id",
            f"la película tiene {len(alquileres_activos)} alquiler(es) activo(s). "
            "Espera a que sean devueltos antes de eliminarla",
        )


def _verificar_sin_alquileres_activos_cliente(db, cliente_id: int) -> None:
    """Lanza error si el cliente tiene alquileres activos."""
    alquileres_activos = [
        a for a in db.alquileres
        if a.cliente_id == cliente_id and not a.devuelto
    ]
    if alquileres_activos:
        raise ClienteConAlquileresActivosError(cliente_id)


def _aplicar_cambios_pelicula(pelicula: Pelicula, titulo, genero, director, precio) -> None:
    """Aplica los cambios opcionales a una película."""
    if titulo is not None:
        _validar_no_vacio(titulo, "titulo")
        pelicula.titulo = titulo.strip()
    if genero is not None:
        _validar_genero(genero)
        pelicula.genero = genero.lower().strip()
    if director is not None:
        _validar_no_vacio(director, "director")
        pelicula.director = director.strip()
    if precio is not None:
        _validar_precio(precio)
        pelicula.precio_por_dia = precio


def _aplicar_cambios_cliente(cliente: Cliente, nombre, telefono, email) -> None:
    """Aplica los cambios opcionales a un cliente."""
    if nombre is not None:
        _validar_no_vacio(nombre, "nombre")
        cliente.nombre = nombre.strip()
    if telefono is not None:
        _validar_telefono(telefono)
        cliente.telefono = telefono
    if email is not None:
        _validar_email(email)
        cliente.email = email


def agregar_pelicula(
    titulo: str,
    genero: str,
    anio: int,
    director: str,
    stock: int,
    precio_por_dia: float,
    ruta: Path | None = None,
) -> Pelicula:
    """Registra una nueva película en el catálogo del videoclub.

    Args:
        titulo: Título de la película.
        genero: Género (debe pertenecer a GENEROS_VALIDOS).
        anio: Año de estreno (entre ANIO_MINIMO y el año actual).
        director: Nombre del director.
        stock: Número de copias físicas disponibles (mínimo 1).
        precio_por_dia: Precio por día de alquiler (mayor a 0).
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Pelicula creada con su ID asignado.

    Raises:
        DatoInvalidoError: Si algún campo tiene un valor inválido.
    """
    _validar_no_vacio(titulo, "titulo")
    _validar_no_vacio(director, "director")
    _validar_genero(genero)
    _validar_anio(anio)
    _validar_stock(stock)
    _validar_precio(precio_por_dia)

    db = cargar_base_datos(ruta)
    nueva_pelicula = Pelicula(
        id=siguiente_id(db.peliculas),
        titulo=titulo.strip(),
        genero=genero.lower().strip(),
        anio=anio,
        director=director.strip(),
        stock_total=stock,
        stock_disponible=stock,
        precio_por_dia=precio_por_dia,
    )
    db.peliculas.append(nueva_pelicula)
    guardar_base_datos(db, ruta)
    return nueva_pelicula


def listar_peliculas(ruta: Path | None = None) -> list[Pelicula]:
    """Devuelve todas las películas del catálogo ordenadas por título."""
    db = cargar_base_datos(ruta)
    return sorted(db.peliculas, key=lambda p: p.titulo.lower())


def buscar_pelicula(pelicula_id: int, ruta: Path | None = None) -> Pelicula:
    """Busca y devuelve una película por su ID.

    Args:
        pelicula_id: Identificador único de la película.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Pelicula correspondiente.

    Raises:
        PeliculaNoEncontradaError: Si no existe película con ese ID.
    """
    db = cargar_base_datos(ruta)
    for pelicula in db.peliculas:
        if pelicula.id == pelicula_id:
            return pelicula
    raise PeliculaNoEncontradaError(pelicula_id)


def actualizar_pelicula(
    pelicula_id: int,
    titulo: str | None = None,
    genero: str | None = None,
    director: str | None = None,
    precio_por_dia: float | None = None,
    ruta: Path | None = None,
) -> Pelicula:
    """Actualiza los metadatos de una película existente.

    Args:
        pelicula_id: ID de la película a actualizar.
        titulo: Nuevo título. Opcional.
        genero: Nuevo género. Opcional.
        director: Nuevo director. Opcional.
        precio_por_dia: Nuevo precio por día. Opcional.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La Pelicula con los datos actualizados.

    Raises:
        PeliculaNoEncontradaError: Si no existe película con ese ID.
        DatoInvalidoError: Si algún valor nuevo es inválido.
    """
    db = cargar_base_datos(ruta)
    for pelicula in db.peliculas:
        if pelicula.id == pelicula_id:
            _aplicar_cambios_pelicula(pelicula, titulo, genero, director, precio_por_dia)
            guardar_base_datos(db, ruta)
            return pelicula
    raise PeliculaNoEncontradaError(pelicula_id)


def eliminar_pelicula(pelicula_id: int, ruta: Path | None = None) -> None:
    """Elimina una película del catálogo si no tiene alquileres activos.

    Args:
        pelicula_id: ID de la película a eliminar.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Raises:
        PeliculaNoEncontradaError: Si no existe película con ese ID.
        DatoInvalidoError: Si la película tiene alquileres activos pendientes.
    """
    db = cargar_base_datos(ruta)
    _buscar_pelicula_o_error(db, pelicula_id)
    _verificar_sin_alquileres_activos_pelicula(db, pelicula_id)
    db.peliculas = [p for p in db.peliculas if p.id != pelicula_id]
    db.alquileres = [a for a in db.alquileres if a.pelicula_id != pelicula_id]
    guardar_base_datos(db, ruta)


def registrar_cliente(
    nombre: str,
    telefono: str,
    email: str,
    ruta: Path | None = None,
) -> Cliente:
    """Registra un nuevo cliente en el sistema.

    Args:
        nombre: Nombre completo del cliente.
        telefono: Teléfono de contacto.
        email: Correo electrónico.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Cliente creada con su ID asignado.

    Raises:
        DatoInvalidoError: Si algún campo tiene un valor inválido.
    """
    _validar_no_vacio(nombre, "nombre")
    _validar_telefono(telefono)
    _validar_email(email)

    db = cargar_base_datos(ruta)
    nuevo_cliente = Cliente(
        id=siguiente_id(db.clientes),
        nombre=nombre.strip(),
        telefono=telefono,
        email=email,
    )
    db.clientes.append(nuevo_cliente)
    guardar_base_datos(db, ruta)
    return nuevo_cliente


def listar_clientes(ruta: Path | None = None) -> list[Cliente]:
    """Devuelve todos los clientes registrados ordenados por nombre."""
    db = cargar_base_datos(ruta)
    return sorted(db.clientes, key=lambda c: c.nombre.lower())


def buscar_cliente(cliente_id: int, ruta: Path | None = None) -> Cliente:
    """Busca y devuelve un cliente por su ID.

    Args:
        cliente_id: Identificador único del cliente.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Cliente correspondiente.

    Raises:
        ClienteNoEncontradoError: Si no existe cliente con ese ID.
    """
    db = cargar_base_datos(ruta)
    for cliente in db.clientes:
        if cliente.id == cliente_id:
            return cliente
    raise ClienteNoEncontradoError(cliente_id)


def actualizar_cliente(
    cliente_id: int,
    nombre: str | None = None,
    telefono: str | None = None,
    email: str | None = None,
    ruta: Path | None = None,
) -> Cliente:
    """Actualiza los datos de un cliente existente.

    Args:
        cliente_id: ID del cliente a actualizar.
        nombre: Nuevo nombre. Opcional.
        telefono: Nuevo teléfono. Opcional.
        email: Nuevo email. Opcional.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        El Cliente con los datos actualizados.

    Raises:
        ClienteNoEncontradoError: Si no existe cliente con ese ID.
        DatoInvalidoError: Si algún valor nuevo es inválido.
    """
    db = cargar_base_datos(ruta)
    for cliente in db.clientes:
        if cliente.id == cliente_id:
            _aplicar_cambios_cliente(cliente, nombre, telefono, email)
            guardar_base_datos(db, ruta)
            return cliente
    raise ClienteNoEncontradoError(cliente_id)


def eliminar_cliente(cliente_id: int, ruta: Path | None = None) -> None:
    """Elimina un cliente si no tiene alquileres activos.

    Args:
        cliente_id: ID del cliente a eliminar.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Raises:
        ClienteNoEncontradoError: Si no existe cliente con ese ID.
        ClienteConAlquileresActivosError: Si el cliente tiene alquileres pendientes.
    """
    db = cargar_base_datos(ruta)
    _buscar_cliente_o_error(db, cliente_id)
    _verificar_sin_alquileres_activos_cliente(db, cliente_id)
    db.clientes = [c for c in db.clientes if c.id != cliente_id]
    db.alquileres = [a for a in db.alquileres if a.cliente_id != cliente_id]
    guardar_base_datos(db, ruta)


def crear_alquiler(
    cliente_id: int,
    pelicula_id: int,
    dias: int,
    ruta: Path | None = None,
) -> Alquiler:
    """Registra un nuevo alquiler tras verificar stock y validar los datos.

    Args:
        cliente_id: ID del cliente que alquila.
        pelicula_id: ID de la película a alquilar.
        dias: Número de días del alquiler (entre 1 y 30).
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Alquiler creada con su costo calculado.

    Raises:
        ClienteNoEncontradoError: Si el cliente no existe.
        PeliculaNoEncontradaError: Si la película no existe.
        SinStockError: Si no hay copias disponibles.
        DatoInvalidoError: Si los días están fuera del rango permitido.
    """
    _validar_dias(dias)
    db = cargar_base_datos(ruta)
    _buscar_cliente_o_error(db, cliente_id)
    pelicula = _buscar_pelicula_o_error(db, pelicula_id)
    _verificar_stock_disponible(pelicula)
    hoy = date.today()
    nuevo_alquiler = Alquiler(
        id=siguiente_id(db.alquileres),
        cliente_id=cliente_id,
        pelicula_id=pelicula_id,
        fecha_inicio=hoy.isoformat(),
        fecha_devolucion_esperada=(hoy + timedelta(days=dias)).isoformat(),
        dias_alquiler=dias,
        costo_total=round(pelicula.precio_por_dia * dias, 2),
    )
    pelicula.stock_disponible -= 1
    db.alquileres.append(nuevo_alquiler)
    guardar_base_datos(db, ruta)
    return nuevo_alquiler


def devolver_pelicula(alquiler_id: int, ruta: Path | None = None) -> Alquiler:
    """Registra la devolución de una película y repone el stock.

    Args:
        alquiler_id: ID del alquiler a cerrar.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        El Alquiler actualizado con la fecha real de devolución.

    Raises:
        AlquilerNoEncontradoError: Si no existe alquiler con ese ID.
        AlquilerYaDevueltoError: Si el alquiler ya estaba devuelto.
    """
    db = cargar_base_datos(ruta)
    alquiler = _buscar_alquiler_o_error(db, alquiler_id)
    _registrar_devolucion(alquiler, db)
    guardar_base_datos(db, ruta)
    return alquiler


def listar_alquileres(
    solo_activos: bool = False,
    ruta: Path | None = None,
) -> list[Alquiler]:
    """Devuelve todos los alquileres, opcionalmente filtrando solo los activos.

    Args:
        solo_activos: Si es True, devuelve solo los alquileres no devueltos.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        Lista de alquileres ordenada por fecha de inicio descendente.
    """
    db = cargar_base_datos(ruta)
    alquileres = db.alquileres
    if solo_activos:
        alquileres = [a for a in alquileres if not a.devuelto]
    return sorted(alquileres, key=lambda a: a.fecha_inicio, reverse=True)


def buscar_alquiler(alquiler_id: int, ruta: Path | None = None) -> Alquiler:
    """Busca y devuelve un alquiler por su ID.

    Args:
        alquiler_id: Identificador único del alquiler.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        La instancia de Alquiler correspondiente.

    Raises:
        AlquilerNoEncontradoError: Si no existe alquiler con ese ID.
    """
    db = cargar_base_datos(ruta)
    for alquiler in db.alquileres:
        if alquiler.id == alquiler_id:
            return alquiler
    raise AlquilerNoEncontradoError(alquiler_id)


def historial_cliente(
    cliente_id: int, ruta: Path | None = None
) -> list[Alquiler]:
    """Devuelve el historial completo de alquileres de un cliente.

    Args:
        cliente_id: ID del cliente a consultar.
        ruta: Ruta personalizada al archivo JSON. Opcional.

    Returns:
        Lista de alquileres del cliente ordenada por fecha descendente.

    Raises:
        ClienteNoEncontradoError: Si no existe cliente con ese ID.
    """
    db = cargar_base_datos(ruta)
    if not any(c.id == cliente_id for c in db.clientes):
        raise ClienteNoEncontradoError(cliente_id)
    historial = [a for a in db.alquileres if a.cliente_id == cliente_id]
    return sorted(historial, key=lambda a: a.fecha_inicio, reverse=True)