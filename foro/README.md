# El Muro — Foro Público

Aplicación de foro con registro, login y muro público de mensajes.

## Estructura del proyecto

```
foro/
├── backend/
│   ├── app.py           # API REST (Flask)
│   ├── db.py            # Capa de base de datos JSON
│   ├── requirements.txt # Dependencias Python
│   └── data/            # Archivos JSON (se crean automáticamente)
│       ├── users.json   # Usuarios y contraseñas hasheadas
│       └── posts.json   # Mensajes del muro
├── frontend/
│   └── index.html       # App completa (HTML + CSS + JS)
└── README.md
```

## Requisitos

- Python 3.10 o superior → https://python.org

## Instalación y arranque

### 1. Instala las dependencias (solo la primera vez)
```bash
cd foro
python -m pip install -r backend/requirements.txt
```

### 2. Arranca el servidor
```bash
python backend/app.py
```

### 3. Abre el navegador
```
http://localhost:3000
```

Para parar el servidor: `Ctrl + C`

## Próximas veces

Solo necesitas ejecutar desde la carpeta `foro`:
```bash
python backend/app.py
```

## API REST

| Método | Ruta            | Descripción                  | Auth |
|--------|-----------------|------------------------------|------|
| POST   | /api/register   | Crear cuenta                 | No   |
| POST   | /api/login      | Iniciar sesión               | No   |
| GET    | /api/posts      | Ver todos los mensajes       | No   |
| POST   | /api/posts      | Publicar mensaje             | Sí   |
| DELETE | /api/posts/:id  | Eliminar propio mensaje      | Sí   |

## Base de datos JSON

**users.json** — tabla de usuarios:
```json
{
  "users": [
    {
      "id": "uuid",
      "username": "nombre",
      "password": "$2b$...hash bcrypt...",
      "createdAt": "2024-01-01T00:00:00.000Z"
    }
  ]
}
```

**posts.json** — tabla de mensajes:
```json
{
  "posts": [
    {
      "id": "uuid",
      "content": "Texto del mensaje",
      "author": "nombre",
      "authorId": "uuid",
      "createdAt": "2024-01-01T00:00:00.000Z"
    }
  ]
}
```

## Seguridad
- Contraseñas hasheadas con **bcrypt** (10 salt rounds)
- Autenticación con **JWT** (expira en 7 días)
- Usuarios solo pueden eliminar sus propios mensajes
- Mensajes limitados a 500 caracteres
