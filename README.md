# leads-tracker

Instrucciones rápidas para ejecutar y conectar a una base de datos MySQL (RDS).

Requisitos de entorno:

- Python 3.10+
- Variables de entorno para la base de datos (ver ejemplo abajo)

Variables de entorno (usar `.env` localmente o configurar en el entorno de despliegue):

```
DB_HOST=tu-host-rds.us-east-1.rds.amazonaws.com
DB_PORT=3306
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
DB_NAME=nombre_base
# Opcional: DATABASE_URL=mysql://user:pass@host:port/dbname (usa esta si la prefieres)
```

Ejemplo de creación de tabla (ejecutar en la DB una vez):

```sql
CREATE TABLE IF NOT EXISTS leads (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre_completo VARCHAR(255) NOT NULL,
	correo VARCHAR(255) NOT NULL,
	telefono VARCHAR(50),
	interes VARCHAR(100),
	fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Ejecutar la aplicación localmente:

```powershell
pip install -r requirements.txt
# Crear .env con las variables anteriores o exportarlas
python .\app.py
```

Notas de despliegue:

- En AWS RDS, asegúrate de configurar el grupo de seguridad para permitir conexiones desde la IP o VPC de tu servidor.
- Puedes usar `DATABASE_URL` en formato `mysql://user:pass@host:port/dbname` para pasar la conexión como una única variable.
- La aplicación usa un pool de conexiones (`mysql.connector.pooling`) y parámetros `DB_POOL_SIZE` para ajustar concurrencia.

Si quieres, genero también un archivo `docker-compose.yml` o `Dockerfile` listo para desplegar.