from flask import Flask, render_template, request, redirect
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv
import os
import logging
from urllib.parse import urlparse

# Cargar variables del archivo .env
load_dotenv()

# Leer configuración desde variables de entorno (RDS)
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", 5))

# También se soporta DATABASE_URL en formato mysql://user:pass@host:port/dbname
DATABASE_URL = os.getenv("DATABASE_URL")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuración rápida solicitada (ATENCIÓN: credenciales en código, no recomendado para producción)
app.secret_key = "clave_secreta_segura"

# Valores hardcode para subir rápidamente (se sobrescriben las variables leídas del .env)
DB_HOST = "web3.cbg02wqwm4kf.us-east-1.rds.amazonaws.com"
DB_PORT = 3306
DB_USER = "admin"  # usuario RDS
DB_PASSWORD = "123456789"  # contraseña RDS
DB_NAME = "crudleads"  # nombre de la base de datos

app.config["MYSQL_HOST"] = DB_HOST
app.config["MYSQL_PORT"] = DB_PORT
app.config["MYSQL_USER"] = DB_USER
app.config["MYSQL_PASSWORD"] = DB_PASSWORD
app.config["MYSQL_DB"] = DB_NAME

# Si no se proporciona DATABASE_URL en entorno, construimos uno desde los valores hardcode
if not DATABASE_URL:
    DATABASE_URL = f"mysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Pool de conexiones (se inicializa en startup)
db_pool = None


def init_db_pool():
    """Inicializa el pool de conexiones usando variables de entorno.

    Prioridad: si existe `DATABASE_URL` se parsea, si no se usan las variables
    individuales `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.
    """
    global db_pool
    if db_pool:
        return

    cfg = {
        'pool_name': 'leads_pool',
        'pool_size': DB_POOL_SIZE,
        'pool_reset_session': True,
    }

    if DATABASE_URL:
        try:
            parsed = urlparse(DATABASE_URL)
            cfg.update({
                'host': parsed.hostname,
                'user': parsed.username,
                'password': parsed.password,
                'database': parsed.path.lstrip('/'),
                'port': parsed.port or DB_PORT,
            })
            logger.info('Usando DATABASE_URL para configurar conexión MySQL')
        except Exception as e:
            logger.error('ERROR parseando DATABASE_URL: %s', e)
            raise
    else:
        # Validar configuración mínima
        if not (DB_HOST and DB_USER and DB_PASSWORD and DB_NAME):
            raise RuntimeError('Faltan variables de entorno de base de datos. Configure DB_HOST, DB_USER, DB_PASSWORD y DB_NAME o DATABASE_URL')
        cfg.update({
            'host': DB_HOST,
            'user': DB_USER,
            'password': DB_PASSWORD,
            'database': DB_NAME,
            'port': DB_PORT,
        })

    # Crear pool
    try:
        db_pool = pooling.MySQLConnectionPool(**cfg)
        logger.info('Pool de conexiones inicializado (size=%s)', DB_POOL_SIZE)
    except Exception as e:
        logger.exception('No se pudo inicializar el pool de conexiones: %s', e)
        raise


def get_db_connection():
    """Obtiene una conexión desde el pool.

    Llamar a `init_db_pool()` al iniciar la app (o se inicializa a demanda).
    """
    global db_pool
    if db_pool is None:
        init_db_pool()
    try:
        return db_pool.get_connection()
    except Exception:
        # Reintentar una vez después de reiniciar el pool
        init_db_pool()
        return db_pool.get_connection()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        telefono = request.form['telefono']
        interes = request.form['interes']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (nombre_completo, correo, telefono, interes) VALUES (%s, %s, %s, %s)",
            (nombre, correo, telefono, interes)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return redirect('/')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM leads ORDER BY fecha_registro DESC")
    leads = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('index.html', leads=leads)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
