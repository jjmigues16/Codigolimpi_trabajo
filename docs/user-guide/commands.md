# 🖥️ Comandos CLI

## Películas

### Agregar película
```bash
uv run python main.py peliculas agregar \
  --titulo "Titulo" \
  --genero "drama" \
  --anio 2020 \
  --director "Director" \
  --stock 3 \
  --precio 5000
```

### Listar películas
```bash
uv run python main.py peliculas listar
```

### Ver detalle de una película
```bash
uv run python main.py peliculas ver 1
```

### Actualizar película
```bash
uv run python main.py peliculas actualizar 1 --titulo "Nuevo Titulo"
```

### Eliminar película
```bash
uv run python main.py peliculas eliminar 1 --si
```

!!! warning "Precaución"
    No se puede eliminar una película con alquileres activos.

---

## Clientes

### Registrar cliente
```bash
uv run python main.py clientes registrar \
  --nombre "Juan Pérez" \
  --telefono "3001234567" \
  --email "juan@email.com"
```

### Listar clientes
```bash
uv run python main.py clientes listar
```

### Ver detalle de un cliente
```bash
uv run python main.py clientes ver 1
```

### Actualizar cliente
```bash
uv run python main.py clientes actualizar 1 --email "nuevo@email.com"
```

### Eliminar cliente
```bash
uv run python main.py clientes eliminar 1 --si
```

!!! warning "Precaución"
    No se puede eliminar un cliente con alquileres activos.

---

## Alquileres

### Crear alquiler
```bash
uv run python main.py alquileres nuevo \
  --cliente 1 \
  --pelicula 1 \
  --dias 7
```

### Listar alquileres
```bash
uv run python main.py alquileres listar
```

### Ver solo alquileres activos
```bash
uv run python main.py alquileres listar --activos
```

### Ver detalle de un alquiler
```bash
uv run python main.py alquileres ver 1
```

### Registrar devolución
```bash
uv run python main.py alquileres devolver 1
```

### Ver historial de un cliente
```bash
uv run python main.py alquileres historial 1
```

!!! info "Días de alquiler"
    El número de días debe estar entre **1 y 30**.