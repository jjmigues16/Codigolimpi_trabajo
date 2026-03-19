# 💾 Persistencia de Datos

## ¿Cómo funciona?

VideoClub almacena todos los datos en un único archivo JSON ubicado en:
```
data/database.json
```

Este archivo se crea automáticamente la primera vez que se ejecuta cualquier comando que modifique datos.

## Estructura del archivo JSON
```json
{
  "peliculas": [
    {
      "id": 1,
      "titulo": "Inception",
      "genero": "ciencia ficcion",
      "anio": 2010,
      "director": "Christopher Nolan",
      "stock_total": 3,
      "stock_disponible": 2,
      "precio_por_dia": 5000.0
    }
  ],
  "clientes": [
    {
      "id": 1,
      "nombre": "Juan Pérez",
      "telefono": "3001234567",
      "email": "juan@email.com",
      "activo": true
    }
  ],
  "alquileres": [
    {
      "id": 1,
      "cliente_id": 1,
      "pelicula_id": 1,
      "fecha_inicio": "2026-03-18",
      "fecha_devolucion_esperada": "2026-03-25",
      "dias_alquiler": 7,
      "costo_total": 35000.0,
      "devuelto": false,
      "fecha_devolucion_real": null
    }
  ]
}
```

## Capa de storage

!!! info "Única capa autorizada"
    Solo el módulo `storage.py` puede leer y escribir el archivo JSON. Ninguna otra capa accede directamente al archivo.

La capa de persistencia expone tres funciones principales:

| Función | Descripción |
|---|---|
| `cargar_base_datos()` | Lee y deserializa el archivo JSON |
| `guardar_base_datos()` | Serializa y escribe el archivo JSON |
| `siguiente_id()` | Genera el próximo ID autoincremental |

## Serialización de modelos

Cada modelo implementa dos métodos para la serialización:

- `to_dict()` — convierte la instancia a diccionario para guardar en JSON
- `from_dict()` — crea una instancia a partir de un diccionario leído del JSON

!!! tip "Primera ejecución"
    Si el archivo `database.json` no existe, el sistema retorna una base de datos vacía en lugar de lanzar un error.