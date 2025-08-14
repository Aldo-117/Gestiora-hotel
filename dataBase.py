import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt
import json
import os

class DatabaseManager:
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'database': 'python',
            'user': 'postgres',
            'password': '2806',
            'port': '5432'
        }
        print("Configuración de la base de datos inicializada.")

    def create_connection(self):
        """Crear conexión a PostgreSQL"""
        try:
            connection = psycopg2.connect(**self.db_config)
            return connection
        except psycopg2.Error as e:
            print(f"Error conectando a PostgreSQL: {e}")
            return None
    
    def create_tables(self):
        """Crear todas las tablas necesarias"""
        connection = self.create_connection()
        if not connection:
            return False
            
        cursor = connection.cursor()
        
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_config (
                    id SERIAL PRIMARY KEY,
                    nombre_hotel VARCHAR(200) NOT NULL,
                    direccion TEXT NOT NULL,
                    telefono VARCHAR(50) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    checkin_time TIME DEFAULT '15:00',
                    checkout_time TIME DEFAULT '11:00',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tipos_habitacion (
                    id SERIAL PRIMARY KEY,
                    nombre VARCHAR(100) NOT NULL,
                    precio_noche DECIMAL(10,2) NOT NULL,
                    descripcion TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS habitaciones (
                    id SERIAL PRIMARY KEY,
                    numero VARCHAR(10) UNIQUE NOT NULL,
                    tipo_id INTEGER REFERENCES tipos_habitacion(id),
                    estado VARCHAR(20) DEFAULT 'disponible',
                    piso INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id SERIAL PRIMARY KEY,
                    nombre VARCHAR(100) NOT NULL,
                    apellido VARCHAR(100) NOT NULL,
                    telefono VARCHAR(50),
                    email VARCHAR(100),
                    direccion TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reservas (
                    id SERIAL PRIMARY KEY,
                    cliente_id INTEGER REFERENCES clientes(id),
                    habitacion_id INTEGER REFERENCES habitaciones(id),
                    fecha_entrada DATE NOT NULL,
                    fecha_salida DATE NOT NULL,
                    estado VARCHAR(20) DEFAULT 'pendiente',
                    total DECIMAL(10,2),
                    notas TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registros_estancia (
                    id SERIAL PRIMARY KEY,
                    reserva_id INTEGER REFERENCES reservas(id),
                    checkin_datetime TIMESTAMP,
                    checkout_datetime TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pagos (
                    id SERIAL PRIMARY KEY,
                    reserva_id INTEGER REFERENCES reservas(id),
                    monto DECIMAL(10,2) NOT NULL,
                    metodo_pago VARCHAR(50) NOT NULL,
                    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notas TEXT
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS facturas (
                    id SERIAL PRIMARY KEY,
                    reserva_id INTEGER REFERENCES reservas(id),
                    numero_factura VARCHAR(50) UNIQUE NOT NULL,
                    fecha_emision DATE DEFAULT CURRENT_DATE,
                    subtotal DECIMAL(10,2),
                    impuestos DECIMAL(10,2),
                    total DECIMAL(10,2),
                    estado VARCHAR(20) DEFAULT 'emitida'
                )
            """)
            
            connection.commit()
            print("Tablas creadas exitosamente")
            return True
            
        except psycopg2.Error as e:
            print(f"Error creando tablas: {e}")
            connection.rollback()
            return False
            
        finally:
            cursor.close()
            connection.close()
    
    def create_default_user(self):
        """Crear usuario por defecto"""
        connection = self.create_connection()
        if not connection:
            return False
            
        cursor = connection.cursor()
        
        try:
            password = "password"
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
            
            cursor.execute("""
                INSERT INTO usuarios (username, password_hash) 
                VALUES (%s, %s) 
                ON CONFLICT (username) DO NOTHING
            """, ("username", password_hash.decode('utf-8')))
            
            connection.commit()
            print("Usuario por defecto creado: username/password")
            return True
            
        except psycopg2.Error as e:
            print(f"Error creando usuario: {e}")
            connection.rollback()
            return False
            
        finally:
            cursor.close()
            connection.close()
    
    def insert_sample_data(self):
        """Insertar datos de ejemplo"""
        connection = self.create_connection()
        if not connection:
            return False
            
        cursor = connection.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO tipos_habitacion (nombre, precio_noche, descripcion) 
                VALUES 
                    ('Individual', 50.00, 'Habitación para una persona'),
                    ('Doble', 75.00, 'Habitación para dos personas'),
                    ('Suite', 120.00, 'Suite de lujo con sala de estar')
                ON CONFLICT DO NOTHING
            """)
            
            for i in range(1, 21):
                tipo_id = 1 if i <= 10 else (2 if i <= 15 else 3)
                cursor.execute("""
                    INSERT INTO habitaciones (numero, tipo_id, piso) 
                    VALUES (%s, %s, %s) 
                    ON CONFLICT (numero) DO NOTHING
                """, (f"{i:03d}", tipo_id, (i-1)//5 + 1))
            
            connection.commit()
            print("Datos de ejemplo insertados")
            return True
            
        except psycopg2.Error as e:
            print(f"Error insertando datos: {e}")
            connection.rollback()
            return False
            
        finally:
            cursor.close()
            connection.close()
    
    def verify_user(self, username, password):
        """Verificar credenciales de usuario"""
        connection = self.create_connection()
        if not connection:
            return False
            
        cursor = connection.cursor(cursor_factory=RealDictCursor)
        
        try:
            cursor.execute("SELECT password_hash FROM usuarios WHERE username = %s", (username,))
            user = cursor.fetchone()
            
            if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                return True
            return False
            
        except psycopg2.Error as e:
            print(f"Error verificando usuario: {e}")
            return False
            
        finally:
            cursor.close()
            connection.close()

def setup_database():
    """Función principal para configurar la base de datos"""
    print("Configurando base de datos...")
    
    db_manager = DatabaseManager()
    
    if db_manager.create_tables():
        print("✓ Tablas creadas")
        
        if db_manager.create_default_user():
            print("✓ Usuario por defecto creado")
            
            if db_manager.insert_sample_data():
                print("✓ Datos de ejemplo insertados")
                print("\n¡Base de datos configurada exitosamente!")
                print("Usuario: username")
                print("Contraseña: password")
                return True
    
    print("❌ Error configurando la base de datos")
    return False

if __name__ == "__main__":
    setup_database()