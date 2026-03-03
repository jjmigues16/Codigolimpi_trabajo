"""Interfaz de línea de comandos (CLI) del sistema de alquiler de películas.

Utiliza Typer para definir los comandos y Rich para renderizar tablas y paneles
con colores en la terminal. Este módulo solo se encarga de la interacción con
el usuario; toda la lógica reside en videoclub.services.
"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from videoclub.exceptions import VideoClubError
from videoclub.services import (
    actualizar_cliente,
    actualizar_pelicula,
    agregar_pelicula,
    buscar_alquiler,
    buscar_cliente,
    buscar_pelicula,
    crear_alquiler,
    devolver_pelicula,
    eliminar_cliente,
    eliminar_pelicula,
    historial_cliente,
    listar_alquileres,
    listar_clientes,
    listar_peliculas,
    registrar_cliente,
)

app = typer.Typer(
    name="videoclub",
    help="🎬  VideoClub — Sistema de gestión de alquiler de películas.",
    add_completion=False,
    rich_markup_mode="rich",
)
peliculas_app = typer.Typer(help="Gestión del catálogo de películas.")
clientes_app = typer.Typer(help="Gestión de clientes registrados.")
alquileres_app = typer.Typer(help="Gestión de alquileres y devoluciones.")

app.add_typer(peliculas_app, name="peliculas")
app.add_typer(clientes_app, name="clientes")
app.add_typer(alquileres_app, name="alquileres")

console = Console()


def _error(exc: VideoClubError) -> None:
    """Imprime el mensaje de error con formato Rich y detiene la ejecución."""
    console.print(f"\n[bold red]❌  Error:[/bold red] {exc}\n")
    raise typer.Exit(code=1)


def _ok(mensaje: str) -> None:
    """Imprime un mensaje de éxito con formato Rich."""
    console.print(f"\n[bold green]✅  {mensaje}[/bold green]\n")


@peliculas_app.command("agregar")
def cmd_agregar_pelicula(
    titulo: str = typer.Option(..., "--titulo", "-t", help="Título de la película"),
    genero: str = typer.Option(..., "--genero", "-g", help="Género (ej: comedia, drama)"),
    anio: int = typer.Option(..., "--anio", "-a", help="Año de estreno"),
    director: str = typer.Option(..., "--director", "-d", help="Nombre del director"),
    stock: int = typer.Option(..., "--stock", "-s", help="Número de copias disponibles"),
    precio: float = typer.Option(..., "--precio", "-p", help="Precio por día de alquiler"),
) -> None:
    """Agrega una nueva película al catálogo del videoclub."""
    try:
        pelicula = agregar_pelicula(titulo, genero, anio, director, stock, precio)
        console.print(
            Panel(
                f"[bold]ID:[/bold]          {pelicula.id}\n"
                f"[bold]Título:[/bold]      {pelicula.titulo}\n"
                f"[bold]Género:[/bold]      {pelicula.genero.capitalize()}\n"
                f"[bold]Año:[/bold]         {pelicula.anio}\n"
                f"[bold]Director:[/bold]    {pelicula.director}\n"
                f"[bold]Stock:[/bold]       {pelicula.stock_total} copias\n"
                f"[bold]Precio/día:[/bold]  ${pelicula.precio_por_dia:,.0f}",
                title="[bold green]🎬  Película registrada",
                border_style="green",
            )
        )
    except VideoClubError as e:
        _error(e)


@peliculas_app.command("listar")
def cmd_listar_peliculas() -> None:
    """Lista todas las películas del catálogo con su stock actual."""
    peliculas = listar_peliculas()
    if not peliculas:
        console.print("\n[yellow]📭  No hay películas en el catálogo.[/yellow]\n")
        return

    tabla = Table(title="🎬  Catálogo de Películas", border_style="blue", show_lines=True)
    tabla.add_column("ID", style="cyan", justify="right", width=4)
    tabla.add_column("Título", style="white", min_width=20)
    tabla.add_column("Género", style="magenta")
    tabla.add_column("Año", justify="right")
    tabla.add_column("Director", style="yellow")
    tabla.add_column("Stock", justify="center")
    tabla.add_column("Precio/día", justify="right", style="green")

    for p in peliculas:
        stock_text = Text(f"{p.stock_disponible}/{p.stock_total}", justify="center")
        stock_text.stylize("red" if p.stock_disponible == 0 else "green")
        tabla.add_row(
            str(p.id), p.titulo, p.genero.capitalize(), str(p.anio),
            p.director, stock_text, f"${p.precio_por_dia:,.0f}",
        )
    console.print(tabla)


@peliculas_app.command("ver")
def cmd_ver_pelicula(
    pelicula_id: int = typer.Argument(help="ID de la película a consultar"),
) -> None:
    """Muestra el detalle completo de una película."""
    try:
        p = buscar_pelicula(pelicula_id)
        disponible = (
            f"[green]{p.stock_disponible}[/green]"
            if p.stock_disponible > 0
            else "[red]0 — Sin stock[/red]"
        )
        console.print(
            Panel(
                f"[bold]ID:[/bold]            {p.id}\n"
                f"[bold]Título:[/bold]        {p.titulo}\n"
                f"[bold]Género:[/bold]        {p.genero.capitalize()}\n"
                f"[bold]Año:[/bold]           {p.anio}\n"
                f"[bold]Director:[/bold]      {p.director}\n"
                f"[bold]Stock total:[/bold]   {p.stock_total}\n"
                f"[bold]Disponibles:[/bold]   {disponible}\n"
                f"[bold]Precio/día:[/bold]    ${p.precio_por_dia:,.0f}",
                title=f"[bold blue]🎬  Película #{p.id}",
                border_style="blue",
            )
        )
    except VideoClubError as e:
        _error(e)


@peliculas_app.command("actualizar")
def cmd_actualizar_pelicula(
    pelicula_id: int = typer.Argument(help="ID de la película a editar"),
    titulo: str | None = typer.Option(None, "--titulo", "-t"),
    genero: str | None = typer.Option(None, "--genero", "-g"),
    director: str | None = typer.Option(None, "--director", "-d"),
    precio: float | None = typer.Option(None, "--precio", "-p"),
) -> None:
    """Actualiza los metadatos de una película (solo los campos indicados)."""
    try:
        p = actualizar_pelicula(pelicula_id, titulo, genero, director, precio)
        _ok(f"Película #{p.id} '{p.titulo}' actualizada correctamente.")
    except VideoClubError as e:
        _error(e)


@peliculas_app.command("eliminar")
def cmd_eliminar_pelicula(
    pelicula_id: int = typer.Argument(help="ID de la película a eliminar"),
    confirmar: bool = typer.Option(False, "--si", "-y"),
) -> None:
    """Elimina una película del catálogo (solo si no tiene alquileres activos)."""
    if not confirmar:
        console.print("\n[yellow]⚠️   Usa [bold]--si[/bold] para confirmar.[/yellow]\n")
        raise typer.Exit()
    try:
        eliminar_pelicula(pelicula_id)
        _ok(f"Película #{pelicula_id} eliminada del catálogo.")
    except VideoClubError as e:
        _error(e)


@clientes_app.command("registrar")
def cmd_registrar_cliente(
    nombre: str = typer.Option(..., "--nombre", "-n"),
    telefono: str = typer.Option(..., "--telefono", "-t"),
    email: str = typer.Option(..., "--email", "-e"),
) -> None:
    """Registra un nuevo cliente en el sistema."""
    try:
        cliente = registrar_cliente(nombre, telefono, email)
        console.print(
            Panel(
                f"[bold]ID:[/bold]        {cliente.id}\n"
                f"[bold]Nombre:[/bold]    {cliente.nombre}\n"
                f"[bold]Teléfono:[/bold]  {cliente.telefono}\n"
                f"[bold]Email:[/bold]     {cliente.email}",
                title="[bold green]👤  Cliente registrado",
                border_style="green",
            )
        )
    except VideoClubError as e:
        _error(e)


@clientes_app.command("listar")
def cmd_listar_clientes() -> None:
    """Lista todos los clientes registrados."""
    clientes = listar_clientes()
    if not clientes:
        console.print("\n[yellow]📭  No hay clientes registrados.[/yellow]\n")
        return

    tabla = Table(title="👤  Clientes Registrados", border_style="blue", show_lines=True)
    tabla.add_column("ID", style="cyan", justify="right", width=4)
    tabla.add_column("Nombre", style="white", min_width=20)
    tabla.add_column("Teléfono", style="green")
    tabla.add_column("Email", style="magenta")
    tabla.add_column("Estado", justify="center")

    for c in clientes:
        estado = "[green]Activo[/green]" if c.activo else "[red]Inactivo[/red]"
        tabla.add_row(str(c.id), c.nombre, c.telefono, c.email, estado)
    console.print(tabla)


@clientes_app.command("ver")
def cmd_ver_cliente(
    cliente_id: int = typer.Argument(help="ID del cliente a consultar"),
) -> None:
    """Muestra el detalle completo de un cliente."""
    try:
        c = buscar_cliente(cliente_id)
        estado = "[green]Activo[/green]" if c.activo else "[red]Inactivo[/red]"
        console.print(
            Panel(
                f"[bold]ID:[/bold]        {c.id}\n"
                f"[bold]Nombre:[/bold]    {c.nombre}\n"
                f"[bold]Teléfono:[/bold]  {c.telefono}\n"
                f"[bold]Email:[/bold]     {c.email}\n"
                f"[bold]Estado:[/bold]    {estado}",
                title=f"[bold blue]👤  Cliente #{c.id}",
                border_style="blue",
            )
        )
    except VideoClubError as e:
        _error(e)


@clientes_app.command("actualizar")
def cmd_actualizar_cliente(
    cliente_id: int = typer.Argument(help="ID del cliente a editar"),
    nombre: str | None = typer.Option(None, "--nombre", "-n"),
    telefono: str | None = typer.Option(None, "--telefono", "-t"),
    email: str | None = typer.Option(None, "--email", "-e"),
) -> None:
    """Actualiza los datos de un cliente existente."""
    try:
        c = actualizar_cliente(cliente_id, nombre, telefono, email)
        _ok(f"Cliente #{c.id} '{c.nombre}' actualizado correctamente.")
    except VideoClubError as e:
        _error(e)


@clientes_app.command("eliminar")
def cmd_eliminar_cliente(
    cliente_id: int = typer.Argument(help="ID del cliente a eliminar"),
    confirmar: bool = typer.Option(False, "--si", "-y"),
) -> None:
    """Elimina un cliente (solo si no tiene alquileres activos)."""
    if not confirmar:
        console.print("\n[yellow]⚠️   Usa [bold]--si[/bold] para confirmar.[/yellow]\n")
        raise typer.Exit()
    try:
        eliminar_cliente(cliente_id)
        _ok(f"Cliente #{cliente_id} eliminado del sistema.")
    except VideoClubError as e:
        _error(e)


@alquileres_app.command("nuevo")
def cmd_crear_alquiler(
    cliente_id: int = typer.Option(..., "--cliente", "-c"),
    pelicula_id: int = typer.Option(..., "--pelicula", "-p"),
    dias: int = typer.Option(..., "--dias", "-d"),
) -> None:
    """Registra un nuevo alquiler de película para un cliente."""
    try:
        alquiler = crear_alquiler(cliente_id, pelicula_id, dias)
        console.print(
            Panel(
                f"[bold]ID Alquiler:[/bold]         {alquiler.id}\n"
                f"[bold]Cliente ID:[/bold]          {alquiler.cliente_id}\n"
                f"[bold]Película ID:[/bold]         {alquiler.pelicula_id}\n"
                f"[bold]Inicio:[/bold]              {alquiler.fecha_inicio}\n"
                f"[bold]Devolución esperada:[/bold] {alquiler.fecha_devolucion_esperada}\n"
                f"[bold]Días:[/bold]                {alquiler.dias_alquiler}\n"
                f"[bold]Costo total:[/bold]         [green]${alquiler.costo_total:,.0f}[/green]",
                title="[bold green]📼  Alquiler registrado",
                border_style="green",
            )
        )
    except VideoClubError as e:
        _error(e)


@alquileres_app.command("devolver")
def cmd_devolver(
    alquiler_id: int = typer.Argument(help="ID del alquiler a cerrar"),
) -> None:
    """Registra la devolución de una película y repone el stock."""
    try:
        alquiler = devolver_pelicula(alquiler_id)
        console.print(
            Panel(
                f"[bold]Alquiler ID:[/bold]   {alquiler.id}\n"
                f"[bold]Película ID:[/bold]   {alquiler.pelicula_id}\n"
                f"[bold]Devuelto el:[/bold]   [green]{alquiler.fecha_devolucion_real}[/green]",
                title="[bold cyan]📬  Devolución registrada",
                border_style="cyan",
            )
        )
    except VideoClubError as e:
        _error(e)


@alquileres_app.command("listar")
def cmd_listar_alquileres(
    solo_activos: bool = typer.Option(False, "--activos", "-a"),
) -> None:
    """Lista todos los alquileres. Usa --activos para ver solo los pendientes."""
    alquileres = listar_alquileres(solo_activos=solo_activos)
    titulo = "📼  Alquileres Activos" if solo_activos else "📼  Todos los Alquileres"

    if not alquileres:
        console.print("\n[yellow]📭  No hay alquileres para mostrar.[/yellow]\n")
        return

    tabla = Table(title=titulo, border_style="magenta", show_lines=True)
    tabla.add_column("ID", style="cyan", justify="right", width=4)
    tabla.add_column("Cliente", justify="right")
    tabla.add_column("Película", justify="right")
    tabla.add_column("Inicio")
    tabla.add_column("Devolución", style="yellow")
    tabla.add_column("Días", justify="right")
    tabla.add_column("Costo", justify="right", style="green")
    tabla.add_column("Estado", justify="center")

    for a in alquileres:
        estado = "[green]Devuelto[/green]" if a.devuelto else "[yellow]Activo[/yellow]"
        tabla.add_row(
            str(a.id), str(a.cliente_id), str(a.pelicula_id),
            a.fecha_inicio, a.fecha_devolucion_esperada,
            str(a.dias_alquiler), f"${a.costo_total:,.0f}", estado,
        )
    console.print(tabla)


@alquileres_app.command("ver")
def cmd_ver_alquiler(
    alquiler_id: int = typer.Argument(help="ID del alquiler a consultar"),
) -> None:
    """Muestra el detalle completo de un alquiler."""
    try:
        a = buscar_alquiler(alquiler_id)
        estado = "[green]Devuelto[/green]" if a.devuelto else "[yellow]Activo[/yellow]"
        devolucion_real = a.fecha_devolucion_real or "[dim]Pendiente[/dim]"
        console.print(
            Panel(
                f"[bold]ID:[/bold]                  {a.id}\n"
                f"[bold]Cliente ID:[/bold]          {a.cliente_id}\n"
                f"[bold]Película ID:[/bold]         {a.pelicula_id}\n"
                f"[bold]Inicio:[/bold]              {a.fecha_inicio}\n"
                f"[bold]Devolución esperada:[/bold] {a.fecha_devolucion_esperada}\n"
                f"[bold]Devolución real:[/bold]     {devolucion_real}\n"
                f"[bold]Días:[/bold]                {a.dias_alquiler}\n"
                f"[bold]Costo total:[/bold]         [green]${a.costo_total:,.0f}[/green]\n"
                f"[bold]Estado:[/bold]              {estado}",
                title=f"[bold magenta]📼  Alquiler #{a.id}",
                border_style="magenta",
            )
        )
    except VideoClubError as e:
        _error(e)


@alquileres_app.command("historial")
def cmd_historial(
    cliente_id: int = typer.Argument(help="ID del cliente a consultar"),
) -> None:
    """Muestra el historial completo de alquileres de un cliente."""
    try:
        alquileres = historial_cliente(cliente_id)
        if not alquileres:
            console.print(f"\n[yellow]📭  El cliente #{cliente_id} no tiene alquileres.[/yellow]\n")
            return

        tabla = Table(
            title=f"📋  Historial del Cliente #{cliente_id}",
            border_style="blue", show_lines=True,
        )
        tabla.add_column("ID", style="cyan", justify="right", width=4)
        tabla.add_column("Película", justify="right")
        tabla.add_column("Inicio")
        tabla.add_column("Devolución", style="yellow")
        tabla.add_column("Días", justify="right")
        tabla.add_column("Costo", justify="right", style="green")
        tabla.add_column("Estado", justify="center")

        for a in alquileres:
            estado = "[green]Devuelto[/green]" if a.devuelto else "[yellow]Activo[/yellow]"
            tabla.add_row(
                str(a.id), str(a.pelicula_id), a.fecha_inicio,
                a.fecha_devolucion_esperada, str(a.dias_alquiler),
                f"${a.costo_total:,.0f}", estado,
            )
        console.print(tabla)
    except VideoClubError as e:
        _error(e)


if __name__ == "__main__":
    app()