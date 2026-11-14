# servicio-boletos-pwa

PWA de boletos construida con FastAPI, HTML/CSS/JavaScript, Web App Manifest y Service Worker.

## Funcionalidades

- Consulta y configuración de boletos.
- Apartado temporal por 30 segundos.
- Compra y cancelación de reservaciones.
- Prueba de concurrencia desde la interfaz.
- Documentación Swagger en `/docs`.
- Manifest e instalación como PWA cuando se publica bajo HTTPS.
- Service Worker para almacenar el shell de la aplicación.

## Ejecutar con Docker Compose

Requisito: Docker Desktop en ejecución.

```bash
docker compose up -d --build
```

La aplicación queda disponible en:

- PWA: http://localhost:8002
- Swagger: http://localhost:8002/docs
- Salud: http://localhost:8002/api/salud

Comprobar contenedor:

```bash
docker compose ps
```

Ver logs:

```bash
docker compose logs -f
```

Detener y retirar el contenedor:

```bash
docker compose down
```

> `restart: unless-stopped` permite que Docker vuelva a iniciar el contenedor al arrancar Docker Desktop, salvo que lo hayas detenido explícitamente. Para retirarlo por completo usa `docker compose down`.

## Cambiar el puerto local

Por defecto se usa `8002` para no interferir con otros proyectos. Puedes crear un archivo `.env` a partir de `.env.example` y cambiar:

```env
APP_PORT=8003
```

El puerto interno del contenedor continúa siendo `8000`.

## Ejecutar sin Docker

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Subir a GitHub

Repositorio previsto:

```text
servicio-boletos-pwa
```

Primera publicación:

```bash
git init
git add .
git commit -m "Dockeriza PWA de boletos"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/servicio-boletos-pwa.git
git push -u origin main
```

## Despliegue en nube

El proyecto incluye `Dockerfile` y `render.yaml`. Proveedores capaces de construir imágenes Docker pueden desplegar el mismo código sin cambiar la aplicación.

Para que la instalación PWA funcione correctamente fuera de `localhost`, publica el sitio mediante HTTPS.

## Nota sobre los datos

Esta versión mantiene los boletos en memoria. Reiniciar el proceso o el contenedor restablece el sistema a 5 boletos. Esto corresponde al comportamiento original de la práctica; no se añadió persistencia para no modificar su lógica.
