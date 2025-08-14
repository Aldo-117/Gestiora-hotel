import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from psycopg2.extras import RealDictCursor
import datetime
import bcrypt
import customtkinter as ctk
from dataBase import DatabaseManager
from datetime import datetime, date
import os
import platform
import subprocess
from fpdf import FPDF



class LoginWindow:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Sistema de Gestión Hotelera - Login")
        self.window.geometry("450x430")
        self.window.resizable(False, False)
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.center_window()
        
        self.db_manager = DatabaseManager()
        
        self.create_login_interface()
        
    def center_window(self):
        """Centrar la ventana en la pantalla"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_login_interface(self):
        """Crear la interfaz de login"""
        
        main_frame = ctk.CTkFrame(self.window, fg_color="#1e3a5f")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🏨 HOTEL MANAGER",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="white"
        )
        title_label.pack(pady=(40, 10))
        
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Sistema de Gestión Hotelera",
            font=ctk.CTkFont(size=16),
            text_color="#b0c4de"
        )
        subtitle_label.pack(pady=(0, 40))
        
        form_frame = ctk.CTkFrame(main_frame, fg_color="white", corner_radius=15)
        form_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        form_title = ctk.CTkLabel(
            form_frame,
            text="Iniciar Sesión",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1e3a5f"
        )
        form_title.pack(pady=(30, 20))
        
        user_label = ctk.CTkLabel(
            form_frame,
            text="Usuario:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#2c3e50"
        )
        user_label.pack(pady=(10, 5), anchor="w", padx=40)
        
        self.username_entry = ctk.CTkEntry(
            form_frame,
            width=300,
            height=40,
            placeholder_text="Ingrese su usuario",
            font=ctk.CTkFont(size=14),
            corner_radius=8
        )
        self.username_entry.pack(pady=(0, 15), padx=40)
        self.username_entry.insert(0, "username")
        
        pass_label = ctk.CTkLabel(
            form_frame,
            text="Contraseña:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#2c3e50"
        )
        pass_label.pack(pady=(10, 5), anchor="w", padx=40)
        
        self.password_entry = ctk.CTkEntry(
            form_frame,
            width=300,
            height=40,
            placeholder_text="Ingrese su contraseña",
            font=ctk.CTkFont(size=14),
            show="*",
            corner_radius=8
        )
        self.password_entry.pack(pady=(0, 20), padx=40)
        self.password_entry.insert(0, "password")
        
        self.login_button = ctk.CTkButton(
            form_frame,
            text="INGRESAR",
            width=300,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#1e3a5f",
            hover_color="#2c5282",
            corner_radius=8,
            command=self.login
        )
        self.login_button.pack(pady=20)
        
        self.error_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="red"
        )
        self.error_label.pack(pady=(0, 20))
        
        info_frame = ctk.CTkFrame(form_frame, fg_color="#f8f9fa", corner_radius=8)
        info_frame.pack(pady=(0, 30), padx=40, fill="x")
        
        info_label = ctk.CTkLabel(
            info_frame,
            text="Credenciales por defecto:\nUsuario: username\nContraseña: password",
            font=ctk.CTkFont(size=12),
            text_color="#6c757d"
        )
        info_label.pack(pady=15)
        
        self.window.bind('<Return>', lambda event: self.login())
        
    def login(self):
        """Manejar el proceso de login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            self.show_error("Por favor ingrese usuario y contraseña")
            return
        
        if self.db_manager.verify_user(username, password):
            self.error_label.configure(text="")
            self.open_dashboard()
        else:
            self.show_error("Usuario o contraseña incorrectos")
    
    def show_error(self, message):
        """Mostrar mensaje de error"""
        self.error_label.configure(text=message)
        self.window.after(3000, lambda: self.error_label.configure(text=""))
    
    def open_dashboard(self):
        """Abrir el dashboard principal"""
        self.window.destroy()
        dashboard = HotelDashboard()
        dashboard.mainloop()
    
    def run(self):
        """Ejecutar la aplicación"""
        self.window.mainloop()

class HotelDashboard(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Dashboard Hotelero")
        self.geometry("1200x700")
        self.configure(bg="#f0f4f8")

        # Base de datos
        self.db = DatabaseManager()
        
        # Cargar configuración hotel (si existe)
        self.hotel_config = self.load_hotel_config()

        # Configuramos estilos
        self.setup_styles()

        # Layout principal: header arriba, sidebar izquierda, content al centro
        self.create_header()
        self.create_sidebar()
        self.create_content_area()

        # Por defecto mostramos vista de reservas
        self.show_reservas()

    def setup_styles(self):
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TButton', font=('Segoe UI', 11), padding=6, background="#2978b5", foreground='white')
        style.map('TButton', background=[('active', '#145374')])
        style.configure('Sidebar.TButton', background="#1e365a", foreground="white", font=('Segoe UI', 11), padding=8)
        style.map('Sidebar.TButton', background=[('active', '#145374')])
        style.configure('Header.TFrame', background="#1e365a")
        style.configure('Sidebar.TFrame', background="#1e365a")
        style.configure('Content.TFrame', background="white")
        style.configure('Treeview', font=('Segoe UI', 10), rowheight=25)
        style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'))

    def create_header(self):
        self.header = ttk.Frame(self, style='Header.TFrame', height=50)
        self.header.pack(side='top', fill='x')

        # Título a la izquierda
        self.title_label = ttk.Label(self.header, text="Hotel Management Dashboard", background="#1e365a", foreground="white",
                                     font=('Segoe UI', 16, 'bold'))
        self.title_label.pack(side='left', padx=20)

        # Botón configuración a la derecha
        self.config_button = ttk.Button(self.header, text="Configuración", command=self.show_configuracion)
        self.config_button.pack(side='right', padx=20, pady=8)

    def create_sidebar(self):
        self.sidebar = ttk.Frame(self, style='Sidebar.TFrame', width=250)
        self.sidebar.pack(side='left', fill='y')

        # Lista de botones y sus funciones
        botones = [
            ("Reservas", self.show_reservas),
            ("Habitaciones", self.show_habitaciones),
            ("Clientes", self.show_clientes),
            ("Facturación", self.show_facturacion),
            ("Datos Facturación", self.show_datos_facturacion),
            ("Reportes", self.show_reportes),
        ]

        for (text, cmd) in botones:
            b = ttk.Button(self.sidebar, text=text, style='Sidebar.TButton', command=cmd)
            b.pack(fill='x', pady=4, padx=10)

    def create_content_area(self):
        self.content = ttk.Frame(self, style='Content.TFrame')
        self.content.pack(side='left', fill='both', expand=True, padx=15, pady=10)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def load_hotel_config(self):
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return None

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT * FROM hotel_config ORDER BY id DESC LIMIT 1")
            data = cursor.fetchone()
            return data
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar configuración del hotel:\n{e}")
            return None
        finally:
            cursor.close()
            connection.close()

    def save_hotel_config(self, nombre, direccion, telefono, email):
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor()
        try:
            if self.hotel_config:
                # Actualizar configuración existente
                cursor.execute("""
                    UPDATE hotel_config 
                    SET nombre_hotel=%s, direccion=%s, telefono=%s, email=%s, created_at=CURRENT_TIMESTAMP
                    WHERE id=%s
                """, (nombre, direccion, telefono, email, self.hotel_config['id']))
            else:
                # Insertar nueva configuración
                cursor.execute("""
                    INSERT INTO hotel_config (nombre_hotel, direccion, telefono, email)
                    VALUES (%s, %s, %s, %s)
                """, (nombre, direccion, telefono, email))

            connection.commit()
            messagebox.showinfo("Éxito", "Configuración guardada correctamente")
            self.hotel_config = self.load_hotel_config()
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo guardar configuración:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def _obtener_precios_actuales(self):
        """Obtener precios actuales de manera simple"""
        connection = self.db.create_connection()
        if not connection:
            return {}

        try:
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT nombre, precio_noche FROM tipos_habitacion")
            return {tipo['nombre']: "%.2f" % tipo['precio_noche'] for tipo in cursor.fetchall()}
        except Exception as e:
            print(f"Error al obtener precios: {e}")
            return {}
        finally:
            connection.close()

    def _guardar_todo(self):
        """Guardar configuración y precios juntos"""
        # Validar precios
        try:
            precios = {
                'Individual': float(self.precio_individual_var.get()),
                'Doble': float(self.precio_doble_var.get()),
                'Suite': float(self.precio_suite_var.get())
            }
        except ValueError:
            messagebox.showerror("Error", "Los precios deben ser números válidos")
            return

        connection = self.db.create_connection()
        if not connection:
            return

        try:
            cursor = connection.cursor()
        
            if self.hotel_config:
                cursor.execute("""
                    UPDATE hotel_config 
                    SET nombre_hotel=%s, direccion=%s, telefono=%s, email=%s
                    WHERE id=%s
                """, (
                    self.nombre_var.get(),
                    self.direccion_var.get(),
                    self.telefono_var.get(),
                    self.email_var.get(),
                    self.hotel_config['id']
                ))
            else:
                cursor.execute("""
                    INSERT INTO hotel_config (nombre_hotel, direccion, telefono, email)
                    VALUES (%s, %s, %s, %s)
                """, (
                    self.nombre_var.get(),
                    self.direccion_var.get(),
                    self.telefono_var.get(),
                    self.email_var.get()
                    ))

        # 2. Actualizar precios (solo estos 3 tipos)
            for tipo, precio in precios.items():
                cursor.execute("""
                    UPDATE tipos_habitacion 
                    SET precio_noche = %s 
                    WHERE nombre = %s
                    """, (precio, tipo))

            connection.commit()
            messagebox.showinfo("Éxito", "Configuración y precios guardados")
            self.hotel_config = self.load_hotel_config()
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo guardar:\n{e}")
        finally:
            connection.close()

    # --- VISTAS PRINCIPALES ---

    def show_reservas(self):
        """Vista de gestión de reservas"""
        self.clear_content()
        
        # Frame principal con scroll
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Gestión de Reservas", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=10, sticky='w')
        
        # Botones de acción
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='ew')
        
        ttk.Button(btn_frame, text="Nueva Reserva", command=self.crear_reserva).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Modificar Reserva", command=self.modificar_reserva).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Cancelar Reserva", command=self.cancelar_reserva).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Consultar Disponibilidad", command=self.consultar_disponibilidad).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Eliminar Reserva", command=lambda: self.eliminar_reserva(self.reservas_tree)).pack(side="left", padx=5)

        # Treeview para mostrar reservas
        columns = ('id', 'cliente', 'habitacion', 'fecha_entrada', 'fecha_salida', 'estado')
        self.reservas_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        self.reservas_tree.heading('id', text='ID')
        self.reservas_tree.heading('cliente', text='Cliente')
        self.reservas_tree.heading('habitacion', text='Habitación')
        self.reservas_tree.heading('fecha_entrada', text='Entrada')
        self.reservas_tree.heading('fecha_salida', text='Salida')
        self.reservas_tree.heading('estado', text='Estado')
        
        self.reservas_tree.column('id', width=50, anchor='center')
        self.reservas_tree.column('cliente', width=150)
        self.reservas_tree.column('habitacion', width=80, anchor='center')
        self.reservas_tree.column('fecha_entrada', width=100, anchor='center')
        self.reservas_tree.column('fecha_salida', width=100, anchor='center')
        self.reservas_tree.column('estado', width=100, anchor='center')
        
        self.reservas_tree.grid(row=2, column=0, columnspan=3, sticky='nsew', pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.reservas_tree.yview)
        scrollbar.grid(row=2, column=3, sticky='ns')
        self.reservas_tree.configure(yscrollcommand=scrollbar.set)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Cargar datos de la base de datos
        self.cargar_reservas_db()

    def cargar_reservas_db(self):
        """Cargar reservas desde la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT r.id, c.nombre || ' ' || c.apellido as cliente, 
                       h.numero as habitacion, r.fecha_entrada, r.fecha_salida, r.estado
                FROM reservas r
                JOIN clientes c ON r.cliente_id = c.id
                JOIN habitaciones h ON r.habitacion_id = h.id
                ORDER BY r.fecha_entrada DESC
            """)
            reservas = cursor.fetchall()
            
            # Limpiar treeview
            self.reservas_tree.delete(*self.reservas_tree.get_children())
            
            # Insertar datos
            for reserva in reservas:
                self.reservas_tree.insert('', 'end', values=(
                    reserva['id'],
                    reserva['cliente'],
                    reserva['habitacion'],
                    reserva['fecha_entrada'].strftime('%Y-%m-%d'),
                    reserva['fecha_salida'].strftime('%Y-%m-%d'),
                    reserva['estado']
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar reservas:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def crear_reserva(self):
        """Mostrar formulario para crear nueva reserva"""
        popup = tk.Toplevel(self)
        popup.title("Nueva Reserva")
        popup.geometry("600x500")
        
        ttk.Label(popup, text="Nueva Reserva", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')
        
        # Variables para los campos
        self.cliente_var = tk.StringVar()
        self.habitacion_var = tk.StringVar()
        self.fecha_entrada_var = tk.StringVar()
        self.fecha_salida_var = tk.StringVar()
        self.estado_var = tk.StringVar(value="pendiente")
        
        # Campos del formulario
        ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, sticky='w', pady=5)
        
        # Obtener lista de clientes
        clientes = self.obtener_clientes()
        ttk.Combobox(form_frame, textvariable=self.cliente_var, values=clientes).grid(row=0, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Habitación:").grid(row=1, column=0, sticky='w', pady=5)
        
        # Obtener lista de habitaciones disponibles
        habitaciones = self.obtener_habitaciones_disponibles()
        ttk.Combobox(form_frame, textvariable=self.habitacion_var, values=habitaciones).grid(row=1, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Fecha Entrada:").grid(row=2, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.fecha_entrada_var).grid(row=2, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Fecha Salida:").grid(row=3, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.fecha_salida_var).grid(row=3, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Estado:").grid(row=4, column=0, sticky='w', pady=5)
        ttk.Combobox(form_frame, textvariable=self.estado_var, 
                    values=['pendiente', 'confirmada', 'cancelada', 'completada']).grid(row=4, column=1, sticky='ew', padx=5)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Botones
        btn_frame = ttk.Frame(popup)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Guardar", command=lambda: self.guardar_reserva_db(popup)).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=popup.destroy).pack(side='left', padx=10)

        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)       

    def obtener_clientes(self):
        """Obtener lista de clientes para combobox"""
        connection = self.db.create_connection()
        if not connection:
            return []

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT id, nombre, apellido FROM clientes ORDER BY nombre")
            clientes = cursor.fetchall()
            return [f"{c['id']} - {c['nombre']} {c['apellido']}" for c in clientes]
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar clientes:\n{e}")
            return []
        finally:
            cursor.close()
            connection.close()

    def obtener_habitaciones_disponibles(self):
        """Obtener lista de habitaciones disponibles"""
        connection = self.db.create_connection()
        if not connection:
            return []

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT h.id, h.numero, t.nombre as tipo 
                FROM habitaciones h
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                WHERE h.estado = 'disponible'
                ORDER BY h.numero
            """)
            habitaciones = cursor.fetchall()
            return [f"{h['id']} - {h['numero']} ({h['tipo']})" for h in habitaciones]
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar habitaciones:\n{e}")
            return []
        finally:
            cursor.close()
            connection.close()

    def guardar_reserva_db(self, popup):
        """Guardar nueva reserva en la base de datos"""
        # Validar campos
        if not all([self.cliente_var.get(), self.habitacion_var.get(), 
                   self.fecha_entrada_var.get(), self.fecha_salida_var.get()]):
            messagebox.showwarning("Advertencia", "Todos los campos son obligatorios")
            return

        try:
            cliente_id = int(self.cliente_var.get().split(' - ')[0])
            habitacion_id = int(self.habitacion_var.get().split(' - ')[0])
        except:
            messagebox.showerror("Error", "Selección de cliente o habitación inválida")
            return

        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor()
        

        try:
            fecha_entrada = datetime.strptime(self.fecha_entrada_var.get(), '%Y-%m-%d').date()
            fecha_salida = datetime.strptime(self.fecha_salida_var.get(), '%Y-%m-%d').date()
        
            total = self.calcular_total_reserva(habitacion_id, fecha_entrada, fecha_salida)
            cursor.execute("""
                INSERT INTO reservas (cliente_id, habitacion_id, fecha_entrada, fecha_salida, estado, total)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                cliente_id,
                habitacion_id,
                self.fecha_entrada_var.get(),
                self.fecha_salida_var.get(),
                self.estado_var.get(),
                total
            ))
            
            # Actualizar estado de la habitación
            cursor.execute("""
                UPDATE habitaciones SET estado = 'ocupada' WHERE id = %s
            """, (habitacion_id,))
            
            connection.commit()
            messagebox.showinfo("Éxito", "Reserva creada correctamente")
            popup.destroy()
            self.cargar_reservas_db()
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo crear la reserva:\n{e}")
        finally:
            cursor.close()
            connection.close()
    def completar_reserva(self, reserva_id):
        """Marcar reserva como completada y calcular total final"""
        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor()
        try:
        # Calcular el total basado en las noches y el precio de la habitación
            cursor.execute("""
                SELECT 
                    (r.fecha_salida - r.fecha_entrada) AS noches,
                    t.precio_noche
                FROM reservas r
                JOIN habitaciones h ON r.habitacion_id = h.id
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                WHERE r.id = %s
            """, (reserva_id,))
            resultado = cursor.fetchone()
        
            if not resultado:
                raise ValueError("No se encontró la reserva")
            
            noches = resultado[0].days
            precio_noche = resultado[1]
            total = noches * precio_noche

        # Actualizar la reserva
            cursor.execute("""
                UPDATE reservas 
                SET estado = 'completada', total = %s
                WHERE id = %s
            """, (total, reserva_id))
    
            connection.commit()
            messagebox.showinfo("Éxito", f"Reserva completada\nTotal calculado: ${total:.2f}")
            self.cargar_reservas_db()
    
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error", f"No se pudo completar reserva: {e}")
        finally:
            cursor.close()
            connection.close()
    def abrir_formulario_reserva(self, datos_reserva=None):
        popup = tk.Toplevel(self)
        popup.title("Modificar Reserva" if datos_reserva else "Nueva Reserva")
        popup.geometry("600x500")

        ttk.Label(popup, text="Modificar Reserva" if datos_reserva else "Nueva Reserva", font=('Segoe UI', 14, 'bold')).pack(pady=10)

        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')

        self.cliente_var = tk.StringVar()
        self.habitacion_var = tk.StringVar()
        self.fecha_entrada_var = tk.StringVar()
        self.fecha_salida_var = tk.StringVar()
        self.estado_var = tk.StringVar(value="pendiente")

        if datos_reserva:
            clientes = self.obtener_clientes()
            habitaciones = self.obtener_habitaciones_disponibles()
            cliente_str = next((c for c in clientes if c.startswith(str(datos_reserva['cliente_id']) + ' -')), "")
            habitacion_str = next((h for h in habitaciones if h.startswith(str(datos_reserva['habitacion_id']) + ' -')), "")
            self.cliente_var.set(cliente_str)
            self.habitacion_var.set(habitacion_str)
            self.fecha_entrada_var.set(datos_reserva['fecha_entrada'])
            self.fecha_salida_var.set(datos_reserva['fecha_salida'])
            self.estado_var.set(datos_reserva['estado'])

    # Campos del formulario (igual que en crear_reserva)
        ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, sticky='w', pady=5)
        clientes = self.obtener_clientes()
        ttk.Combobox(form_frame, textvariable=self.cliente_var, values=clientes).grid(row=0, column=1, sticky='ew', padx=5)

        ttk.Label(form_frame, text="Habitación:").grid(row=1, column=0, sticky='w', pady=5)
        habitaciones = self.obtener_habitaciones_disponibles()
        ttk.Combobox(form_frame, textvariable=self.habitacion_var, values=habitaciones).grid(row=1, column=1, sticky='ew', padx=5)

        ttk.Label(form_frame, text="Fecha Entrada:").grid(row=2, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.fecha_entrada_var).grid(row=2, column=1, sticky='ew', padx=5)

        ttk.Label(form_frame, text="Fecha Salida:").grid(row=3, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.fecha_salida_var).grid(row=3, column=1, sticky='ew', padx=5)

        ttk.Label(form_frame, text="Estado:").grid(row=4, column=0, sticky='w', pady=5)
        ttk.Combobox(form_frame, textvariable=self.estado_var, 
                values=['pendiente', 'confirmada', 'cancelada', 'completada']).grid(row=4, column=1, sticky='ew', padx=5)

        form_frame.columnconfigure(1, weight=1)

    # Botones
        btn_frame = ttk.Frame(popup)
        btn_frame.pack(pady=10)

    # Aquí puedes poner la función de guardar que prefieras
        ttk.Button(btn_frame, text="Guardar", command=lambda: self.guardar_reserva_db(popup)).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=popup.destroy).pack(side='left', padx=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def modificar_reserva(self):
        selected = self.reservas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una reserva para modificar")
            return
        
        # Obtener datos de la reserva seleccionada
        reserva_id = self.reservas_tree.item(selected)['values'][0]
        
        connection = self.db.create_connection()
        if not connection:
            return
        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT * FROM reservas WHERE id = %s", (reserva_id,))
            datos = cursor.fetchone()
            if datos:
                self.abrir_formulario_reserva(datos)
        except Exception as e:
            messagebox.showerror("Error BD", f"No se pudo obtener datos de la reserva:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def cancelar_reserva(self):
        selected = self.reservas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una reserva para cancelar")
            return
        
        reserva_id = self.reservas_tree.item(selected)['values'][0]
        habitacion_id = self.obtener_id_habitacion_reserva(reserva_id)
        
        if messagebox.askyesno("Confirmar", "¿Está seguro de cancelar esta reserva?"):
            connection = self.db.create_connection()
            if not connection:
                return

            cursor = connection.cursor()
            try:
                # Actualizar estado de la reserva
                cursor.execute("""
                    UPDATE reservas SET estado = 'cancelada' WHERE id = %s
                """, (reserva_id,))
                
                # Liberar la habitación
                cursor.execute("""
                    UPDATE habitaciones SET estado = 'disponible' WHERE id = %s
                """, (habitacion_id,))
                
                connection.commit()
                messagebox.showinfo("Éxito", "Reserva cancelada correctamente")
                self.cargar_reservas_db()
            except Exception as e:
                connection.rollback()
                messagebox.showerror("Error BD", f"No se pudo cancelar la reserva:\n{e}")
            finally:
                cursor.close()
                connection.close()

    def obtener_id_habitacion_reserva(self, reserva_id):
        """Obtener el ID de la habitación asociada a una reserva"""
        connection = self.db.create_connection()
        if not connection:
            return None

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT habitacion_id FROM reservas WHERE id = %s", (reserva_id,))
            result = cursor.fetchone()
            return result['habitacion_id'] if result else None
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al obtener habitación:\n{e}")
            return None
        finally:
            cursor.close()
            connection.close()

    def consultar_disponibilidad(self):
        popup = tk.Toplevel(self)
        popup.title("Consultar Disponibilidad")
        popup.geometry("600x500")
        
        ttk.Label(popup, text="Consultar Disponibilidad", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')
        
        # Campos del formulario
        ttk.Label(form_frame, text="Fecha Entrada:").grid(row=0, column=0, sticky='w', pady=5)
        fecha_entrada_entry = ttk.Entry(form_frame, width=20)
        fecha_entrada_entry.grid(row=0, column=1, sticky='w', padx=5)
        
        ttk.Label(form_frame, text="Fecha Salida:").grid(row=1, column=0, sticky='w', pady=5)
        fecha_salida_entry = ttk.Entry(form_frame, width=20)
        fecha_salida_entry.grid(row=1, column=1, sticky='w', padx=5)
        
        ttk.Label(form_frame, text="Tipo de Habitación:").grid(row=2, column=0, sticky='w', pady=5)
        tipo_var = tk.StringVar()
        tipos = ["Todos"] + self.obtener_tipos_habitacion()
        tipo_cb = ttk.Combobox(form_frame, textvariable=tipo_var, values=tipos, state="readonly")
        tipo_cb.grid(row=2, column=1, sticky='w', padx=5)
        tipo_cb.current(0)

        
        # Botón consultar
        ttk.Button(form_frame, text="Consultar", command=lambda: self.actualizar_disponibilidad(
            fecha_entrada_entry.get(),
            fecha_salida_entry.get(),
            tipo_var.get(),
            tree
            )).grid(row=5, column=0, columnspan=2, pady=10)
        ttk.Label(form_frame, text="Habitaciones disponibles:").grid(row=3, column=0, sticky='w', pady=5)
        columns = ("numero", "tipo", "precio")
        tree = ttk.Treeview(popup, columns=columns, show="headings", height=8)
        tree.heading("numero", text="Número")
        tree.heading("tipo", text="Tipo")
        tree.heading("precio", text="Precio/Noche")
        tree.column("numero", width=80, anchor="center")
        tree.column("tipo", width=150)
        tree.column("precio", width=100, anchor="center")
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def obtener_tipos_habitacion(self):
        """Obtener lista de tipos de habitación"""
        connection = self.db.create_connection()
        if not connection:
            return []

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT nombre FROM tipos_habitacion ORDER BY nombre")
            tipos = cursor.fetchall()
            return [t['nombre'] for t in tipos]
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar tipos de habitación:\n{e}")
            return []
        finally:
            cursor.close()
            connection.close()

    def actualizar_disponibilidad(self, fecha_entrada, fecha_salida, tipo_hab, tree):
        """Actualizar la lista de habitaciones disponibles según los criterios"""
        if not fecha_entrada or not fecha_salida:
            messagebox.showwarning("Advertencia", "Ingrese fechas de entrada y salida")
            return

        try:
            tipo_id = int(tipo_hab.split(' - ')[0]) if tipo_hab!="Todos" else None
        except:
            tipo_id = None

        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            query = """
                SELECT h.id, h.numero, t.nombre as tipo, t.precio_noche
                FROM habitaciones h
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                WHERE h.estado = 'disponible'
                AND h.id NOT IN (
                    SELECT habitacion_id 
                    FROM reservas 
                    WHERE estado != 'cancelada'
                    AND (
                        (fecha_entrada <= %s AND fecha_salida >= %s)
                        OR (fecha_entrada < %s AND fecha_salida > %s)
                        OR (fecha_entrada >= %s AND fecha_entrada < %s)
                    )
                )
            """
            params = [fecha_salida, fecha_entrada, fecha_entrada, fecha_salida, fecha_entrada, fecha_salida]
            
            if tipo_hab:
                query += " AND t.nombre = %s"
                params.append(tipo_hab)
                
            query += " ORDER BY h.numero"
            
            cursor.execute(query, params)
            habitaciones = cursor.fetchall()
            
            for row in tree.get_children():
                tree.delete(row)

            if not habitaciones:
                messagebox.showinfo("Sin resultados", "No hay habitaciones disponibles en ese periodo")
            else:
                for hab in habitaciones:
                    tree.insert("", "end", values=(hab['numero'], hab['tipo'], f"${hab['precio_noche']:.2f}"))
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al consultar disponibilidad:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def eliminar_reserva(self, tree):
    # Obtener la fila seleccionada
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una reserva para eliminar.")
            return

    # Tomar el primer elemento seleccionado
        item = tree.item(seleccion[0])
        reserva_id = item['values'][0]  # asumiendo que la primera columna es el ID

    # Confirmación
        if not messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar la reserva ID {reserva_id}?"):
            return

    # Eliminar en base de datos
        connection = self.db.create_connection()
        if not connection:
            return
        cursor = connection.cursor()
        try:
            cursor.execute("DELETE FROM reservas WHERE id = %s", (reserva_id,))
            connection.commit()
            messagebox.showinfo("Éxito", "Reserva eliminada correctamente.")

        # Quitar del Treeview
            tree.delete(seleccion[0])

        except Exception as e:
            messagebox.showerror("Error BD", f"No se pudo eliminar la reserva:\n{e}")
        finally:
            cursor.close()
            connection.close()


    def show_habitaciones(self):
        """Vista de gestión de habitaciones"""
        self.clear_content()
        
        # Frame principal
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Gestión de Habitaciones", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=10, sticky='w')
        
        # Botones de acción
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='ew')
        
        ttk.Button(btn_frame, text="Registrar Habitación", command=self.registrar_habitacion).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Cambiar Estado", command=self.cambiar_estado_habitacion).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Filtrar por Tipo", command=self.filtrar_habitaciones).pack(side='left', padx=5)
        
        # Treeview para mostrar habitaciones
        columns = ('numero', 'piso', 'tipo', 'estado', 'precio', 'descripcion')
        self.habitaciones_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        self.habitaciones_tree.heading('numero', text='Número')
        self.habitaciones_tree.heading('piso', text='Piso')
        self.habitaciones_tree.heading('tipo', text='Tipo')
        self.habitaciones_tree.heading('estado', text='Estado')
        self.habitaciones_tree.heading('precio', text='Precio')
        self.habitaciones_tree.heading('descripcion', text='Descripción')

        
        self.habitaciones_tree.column('numero', width=70, anchor='center')
        self.habitaciones_tree.column('piso', width=50, anchor='center')
        self.habitaciones_tree.column('tipo', width=100, anchor='center')
        self.habitaciones_tree.column('estado', width=100, anchor='center')
        self.habitaciones_tree.column('precio', width=80, anchor='center')
        self.habitaciones_tree.column('descripcion', width=200)

        
        self.habitaciones_tree.grid(row=2, column=0, columnspan=3, sticky='nsew', pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.habitaciones_tree.yview)
        scrollbar.grid(row=2, column=3, sticky='ns')
        self.habitaciones_tree.configure(yscrollcommand=scrollbar.set)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Cargar datos de la base de datos
        self.cargar_habitaciones_db()

    def cargar_habitaciones_db(self, tipo_id=None):
        """Cargar habitaciones desde la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            query = """
                SELECT h.numero, t.nombre as tipo, h.estado, t.precio_noche, t.descripcion, h.piso
                FROM habitaciones h
                JOIN tipos_habitacion t ON h.tipo_id = t.id
            """
            
            if tipo_id:
                query += " WHERE h.tipo_id = %s"
                params = (tipo_id,)
            else:
                params = None
                
            query += " ORDER BY h.numero"
            
            cursor.execute(query, params if params else None)
            habitaciones = cursor.fetchall()
            
            # Limpiar treeview
            self.habitaciones_tree.delete(*self.habitaciones_tree.get_children())
            
            # Insertar datos
            for hab in habitaciones:
                self.habitaciones_tree.insert('', 'end', values=(
                    hab['numero'],
                    hab['piso'],
                    hab['tipo'],
                    hab['estado'],
                    f"${hab['precio_noche']}",
                    hab['descripcion']
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar habitaciones:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def registrar_habitacion(self):
        """Mostrar formulario para registrar nueva habitación"""
        popup = tk.Toplevel(self)
        popup.title("Registrar Habitación")
        popup.geometry("500x400")
        
        ttk.Label(popup, text="Registrar Nueva Habitación", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')
        
        # Variables para los campos
        self.numero_hab_var = tk.StringVar()
        self.tipo_hab_var = tk.StringVar()
        self.estado_hab_var = tk.StringVar(value="disponible")
        self.piso_hab_var = tk.StringVar()
        
        # Campos del formulario
        ttk.Label(form_frame, text="Número:").grid(row=0, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.numero_hab_var, width=20).grid(row=0, column=1, sticky='w', padx=5)
        
        ttk.Label(form_frame, text="Tipo:").grid(row=1, column=0, sticky='w', pady=5)
        
        # Obtener tipos de habitación
        tipos = self.obtener_tipos_habitacion()
        ttk.Combobox(form_frame, textvariable=self.tipo_hab_var, values=tipos).grid(row=1, column=1, sticky='w', padx=5)
        
        ttk.Label(form_frame, text="Estado:").grid(row=2, column=0, sticky='w', pady=5)
        ttk.Combobox(form_frame, textvariable=self.estado_hab_var, 
                     values=['disponible', 'ocupada', 'mantenimiento']).grid(row=2, column=1, sticky='w', padx=5)
        
        ttk.Label(form_frame, text="Piso:").grid(row=3, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.piso_hab_var, width=20).grid(row=3, column=1, sticky='w', padx=5)
        
        # Botones
        btn_frame = ttk.Frame(popup)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Guardar", command=lambda: self.guardar_habitacion_db(popup)).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=popup.destroy).pack(side='left', padx=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def guardar_habitacion_db(self, popup):
        """Guardar nueva habitación en la base de datos"""
        # Validar campos
        if not all([self.numero_hab_var.get(), self.tipo_hab_var.get()]):
            messagebox.showwarning("Advertencia", "Número y tipo son campos obligatorios")
            return

        try:
            tipo_id = int(self.tipo_hab_var.get().split(' - ')[0])
            piso = int(self.piso_hab_var.get()) if self.piso_hab_var.get() else None
        except:
            messagebox.showerror("Error", "Tipo o piso inválido")
            return

        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO habitaciones (numero, tipo_id, estado, piso)
                VALUES (%s, %s, %s, %s)
            """, (
                self.numero_hab_var.get(),
                tipo_id,
                self.estado_hab_var.get(),
                piso
            ))
            
            connection.commit()
            messagebox.showinfo("Éxito", "Habitación registrada correctamente")
            popup.destroy()
            self.cargar_habitaciones_db()
        except psycopg2.IntegrityError:
            connection.rollback()
            messagebox.showerror("Error", "El número de habitación ya existe")
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo registrar la habitación:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def cambiar_estado_habitacion(self):
        selected = self.habitaciones_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una habitación para cambiar su estado")
            return
        
        # Obtener datos de la habitación seleccionada
        numero_hab = self.habitaciones_tree.item(selected)['values'][0]
        estado_actual = self.habitaciones_tree.item(selected)['values'][2]
        
        # Mostrar diálogo para seleccionar nuevo estado
        popup = tk.Toplevel(self)
        popup.title("Cambiar Estado")
        popup.geometry("300x200")
        
        ttk.Label(popup, text=f"Cambiar estado de habitación {numero_hab}", font=('Segoe UI', 12)).pack(pady=10)
        
        nuevo_estado_var = tk.StringVar(value=estado_actual)
        ttk.Combobox(popup, textvariable=nuevo_estado_var, 
                    values=['disponible', 'ocupada', 'mantenimiento']).pack(pady=10)
        
        ttk.Button(popup, text="Actualizar", 
                  command=lambda: self.actualizar_estado_habitacion(numero_hab, nuevo_estado_var.get(), popup)).pack(pady=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def actualizar_estado_habitacion(self, numero_hab, nuevo_estado, popup):
        """Actualizar el estado de una habitación en la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            return
        cursor = connection.cursor()
        try:
            cursor.execute("""
                UPDATE habitaciones SET estado = %s WHERE id = %s RETURNING id, estado 
            """, (nuevo_estado, (numero_hab)))#cambio numero a id

            connection.commit()
            messagebox.showinfo("Éxito", f"Estado de habitación {numero_hab} actualizado a {nuevo_estado}")
            self.cargar_habitaciones_db()
            popup.destroy()

        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo actualizar el estado:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def filtrar_habitaciones(self):
        # Ventana emergente para filtrar por tipo
        popup = tk.Toplevel(self)
        popup.title("Filtrar Habitaciones")
        popup.geometry("300x150")
        
        ttk.Label(popup, text="Filtrar por Tipo de Habitación", font=('Segoe UI', 12, 'bold')).pack(pady=10)
        
        tipo_var = tk.StringVar()
        tipos = ["Todos"] + self.obtener_tipos_habitacion()
        ttk.Combobox(popup, textvariable=tipo_var, values=tipos).pack(pady=10)
        
        ttk.Button(popup, text="Filtrar", 
                  command=lambda: self.aplicar_filtro_habitaciones(tipo_var.get(), popup)).pack(pady=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def aplicar_filtro_habitaciones(self, tipo, popup):
        popup.destroy()
        
        if tipo == "Todos" or not tipo:
            self.cargar_habitaciones_db()
        else:
            try:
                tipo_id = int(tipo.split(' - ')[0])
                self.cargar_habitaciones_db(tipo_id)
            except:
                messagebox.showerror("Error", "Tipo de habitación inválido")

    def show_clientes(self):
        """Vista de gestión de clientes"""
        self.clear_content()
        
        # Frame principal
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Gestión de Clientes", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=10, sticky='w')
        
        # Botones de acción
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='ew')
        
        ttk.Button(btn_frame, text="Registrar Cliente", command=self.registrar_cliente).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Ver Historial", command=self.ver_historial_cliente).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Buscar Cliente", command=self.buscar_cliente).pack(side='left', padx=5)
        
        # Treeview para mostrar clientes
        columns = ('id', 'nombre', 'telefono', 'email')
        self.clientes_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        self.clientes_tree.heading('id', text='ID')
        self.clientes_tree.heading('nombre', text='Nombre')
        self.clientes_tree.heading('telefono', text='Teléfono')
        self.clientes_tree.heading('email', text='Email')
        
        self.clientes_tree.column('id', width=50, anchor='center')
        self.clientes_tree.column('nombre', width=150)
        self.clientes_tree.column('telefono', width=100)
        self.clientes_tree.column('email', width=150)
        
        self.clientes_tree.grid(row=2, column=0, columnspan=3, sticky='nsew', pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.clientes_tree.yview)
        scrollbar.grid(row=2, column=3, sticky='ns')
        self.clientes_tree.configure(yscrollcommand=scrollbar.set)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Cargar datos de la base de datos
        self.cargar_clientes_db()

    def cargar_clientes_db(self, filtro=None):
        """Cargar clientes desde la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            query = """
                SELECT id, nombre, apellido, telefono, email
                FROM clientes
            """
            
            if filtro:
                query += " WHERE nombre ILIKE %s OR apellido ILIKE %s OR telefono ILIKE %s"
                params = (f"%{filtro}%", f"%{filtro}%", f"%{filtro}%")
            else:
                params = None
                
            query += " ORDER BY nombre, apellido"
            
            cursor.execute(query, params if params else None)
            clientes = cursor.fetchall()
            
            # Limpiar treeview
            self.clientes_tree.delete(*self.clientes_tree.get_children())
            
            # Insertar datos
            for cliente in clientes:
                self.clientes_tree.insert('', 'end', values=(
                    cliente['id'],
                    f"{cliente['nombre']} {cliente['apellido']}",
                    cliente['telefono'],
                    cliente['email']
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar clientes:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def registrar_cliente(self):
        """Mostrar formulario para registrar nuevo cliente"""
        popup = tk.Toplevel(self)
        popup.title("Registrar Cliente")
        popup.geometry("500x400")
        
        ttk.Label(popup, text="Registrar Nuevo Cliente", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')
        
        # Variables para los campos
        self.cliente_nombre_var = tk.StringVar()
        self.cliente_apellido_var = tk.StringVar()
        self.cliente_tel_var = tk.StringVar()
        self.cliente_email_var = tk.StringVar()
        self.cliente_dir_var = tk.StringVar()
        
        # Campos del formulario
        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.cliente_nombre_var, width=30).grid(row=0, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Apellido:").grid(row=1, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.cliente_apellido_var, width=30).grid(row=1, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Teléfono:").grid(row=3, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.cliente_tel_var, width=30).grid(row=3, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Email:").grid(row=4, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.cliente_email_var, width=30).grid(row=4, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Dirección:").grid(row=5, column=0, sticky='w', pady=5)
        ttk.Entry(form_frame, textvariable=self.cliente_dir_var, width=30).grid(row=5, column=1, sticky='ew', padx=5)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Botones
        btn_frame = ttk.Frame(popup)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Guardar", command=lambda: self.guardar_cliente_db(popup)).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=popup.destroy).pack(side='left', padx=10)

        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def guardar_cliente_db(self, popup):
        """Guardar nuevo cliente en la base de datos"""
        # Validar campos obligatorios
        if not all([self.cliente_nombre_var.get(), self.cliente_apellido_var.get()]):
            messagebox.showwarning("Advertencia", "Nombre, apellido son campos obligatorios")
            return

        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO clientes (nombre, apellido, telefono, email, direccion)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                self.cliente_nombre_var.get(),
                self.cliente_apellido_var.get(),
                self.cliente_tel_var.get(),
                self.cliente_email_var.get(),
                self.cliente_dir_var.get()
            ))
            
            connection.commit()
            messagebox.showinfo("Éxito", "Cliente registrado correctamente")
            popup.destroy()
            self.cargar_clientes_db()
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo registrar el cliente:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def ver_historial_cliente(self):
        selected = self.clientes_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para ver su historial")
            return
        
        cliente_id = self.clientes_tree.item(selected)['values'][0]
        
        # Mostrar historial en una nueva ventana
        popup = tk.Toplevel(self)
        popup.title("Historial del Cliente")
        popup.geometry("800x500")
        
        ttk.Label(popup, text=f"Historial del Cliente ID: {cliente_id}", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        # Treeview para mostrar historial
        columns = ('reserva_id', 'habitacion', 'fecha_entrada', 'fecha_salida', 'estado', 'total')
        historial_tree = ttk.Treeview(popup, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        historial_tree.heading('reserva_id', text='Reserva ID')
        historial_tree.heading('habitacion', text='Habitación')
        historial_tree.heading('fecha_entrada', text='Entrada')
        historial_tree.heading('fecha_salida', text='Salida')
        historial_tree.heading('estado', text='Estado')
        historial_tree.heading('total', text='Total')
        
        historial_tree.column('reserva_id', width=80, anchor='center')
        historial_tree.column('habitacion', width=80, anchor='center')
        historial_tree.column('fecha_entrada', width=100, anchor='center')
        historial_tree.column('fecha_salida', width=100, anchor='center')
        historial_tree.column('estado', width=100, anchor='center')
        historial_tree.column('total', width=80, anchor='center')
        
        historial_tree.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(popup, orient='vertical', command=historial_tree.yview)
        scrollbar.pack(side='right', fill='y')
        historial_tree.configure(yscrollcommand=scrollbar.set)
        
        # Cargar historial del cliente
        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT r.id as reserva_id, h.numero as habitacion, 
                       r.fecha_entrada, r.fecha_salida, r.estado, r.total
                FROM reservas r
                JOIN habitaciones h ON r.habitacion_id = h.id
                WHERE r.cliente_id = %s
                ORDER BY r.fecha_entrada DESC
            """, (cliente_id,))
            
            reservas = cursor.fetchall()
            
            for reserva in reservas:
                historial_tree.insert('', 'end', values=(
                    reserva['reserva_id'],
                    reserva['habitacion'],
                    reserva['fecha_entrada'].strftime('%Y-%m-%d'),
                    reserva['fecha_salida'].strftime('%Y-%m-%d'),
                    reserva['estado'],
                    f"${reserva['total']:.2f}" if reserva['total'] else "-"
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar historial:\n{e}")
        finally:
            cursor.close()
            connection.close()
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def buscar_cliente(self):
        # Ventana emergente para buscar cliente
        popup = tk.Toplevel(self)
        popup.title("Buscar Cliente")
        popup.geometry("400x200")
        
        ttk.Label(popup, text="Buscar Cliente", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        search_frame = ttk.Frame(popup)
        search_frame.pack(pady=10, padx=20, fill='x')
        
        ttk.Label(search_frame, text="Criterio de búsqueda:").pack(anchor='w')
        
        search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=search_var, width=30).pack(fill='x', pady=5)
        
        ttk.Button(popup, text="Buscar", 
                  command=lambda: self.ejecutar_busqueda_cliente(search_var.get(), popup)).pack(pady=10)
        popup.transient(self)   
        popup.grab_set()        
        self.wait_window(popup)

    def ejecutar_busqueda_cliente(self, criterio, popup):
        popup.destroy()
        self.cargar_clientes_db(criterio)


        #calcular el pago de las reservas
    def calcular_total_reserva(self, habitacion_id, fecha_entrada, fecha_salida):
        """Calcular el total basado en precio por noche y días"""
        connection = self.db.create_connection()
        if not connection:
            return None

        cursor = connection.cursor()
        try:
        # Obtener precio por noche del tipo de habitación
                    # Calcular días de estadía
            dias = (fecha_salida - fecha_entrada).days
        
        # Obtener precio por noche
            cursor.execute("""
                SELECT t.precio_noche 
                FROM habitaciones h
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                WHERE h.id = %s
            """, (habitacion_id,))
        
            precio_noche = cursor.fetchone()[0]
            return dias * precio_noche
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al calcular total: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

    def show_facturacion(self):
        """Vista de facturación"""
        self.clear_content()
        
        # Frame principal
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Facturación", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=3, pady=10, sticky='w')
        
        # Botones de acción
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='ew')
        
        ttk.Button(btn_frame, text="Generar Factura", command=self.generar_factura).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Ver Facturas", command=self.ver_facturas).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Historial Pagos", command=self.historial_pagos).pack(side='left', padx=5)
        
        # Treeview para mostrar facturas
        columns = ('id', 'numero', 'cliente', 'fecha', 'total', 'estado')
        self.facturas_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        self.facturas_tree.heading('id', text='ID')
        self.facturas_tree.heading('numero', text='N° Factura')
        self.facturas_tree.heading('cliente', text='Cliente')
        self.facturas_tree.heading('fecha', text='Fecha')
        self.facturas_tree.heading('total', text='Total')
        self.facturas_tree.heading('estado', text='Estado')
        
        self.facturas_tree.column('id', width=50, anchor='center')
        self.facturas_tree.column('numero', width=100)
        self.facturas_tree.column('cliente', width=150)
        self.facturas_tree.column('fecha', width=100, anchor='center')
        self.facturas_tree.column('total', width=80, anchor='center')
        self.facturas_tree.column('estado', width=100, anchor='center')
        
        self.facturas_tree.grid(row=2, column=0, columnspan=3, sticky='nsew', pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.facturas_tree.yview)
        scrollbar.grid(row=2, column=3, sticky='ns')
        self.facturas_tree.configure(yscrollcommand=scrollbar.set)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Cargar datos de la base de datos
        self.cargar_facturas_db()

    def cargar_facturas_db(self):
        """Cargar facturas desde la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT f.id, f.numero_factura, c.nombre || ' ' || c.apellido as cliente, 
                       f.fecha_emision, f.total, f.estado
                FROM facturas f
                JOIN reservas r ON f.reserva_id = r.id
                JOIN clientes c ON r.cliente_id = c.id
                ORDER BY f.fecha_emision DESC
            """)
            facturas = cursor.fetchall()
            
            # Limpiar treeview
            self.facturas_tree.delete(*self.facturas_tree.get_children())
            
            # Insertar datos
            for factura in facturas:
                self.facturas_tree.insert('', 'end', values=(
                    factura['id'],
                    factura['numero_factura'],
                    factura['cliente'],
                    factura['fecha_emision'].strftime('%Y-%m-%d'),
                    f"${factura['total']}" if factura['total'] else "-",
                    factura['estado']
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar facturas:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def guardar_factura_db(self, popup):
        """Guardar nueva factura en la base de datos y generar PDF"""
        if not self.reserva_factura_var.get():
            messagebox.showwarning("Advertencia", "Seleccione una reserva")
            return

        try:
            reserva_id = int(self.reserva_factura_var.get().split(' - ')[0])
        except:
            messagebox.showerror("Error", "Selección de reserva inválida")
            return

        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
        # Verificar que la reserva existe y tiene total
            cursor.execute("""
                SELECT r.id, r.total, c.nombre, c.apellido, c.email, 
                       r.fecha_entrada, r.fecha_salida, h.numero, t.nombre as tipo
                FROM reservas r
                JOIN clientes c ON r.cliente_id = c.id
                JOIN habitaciones h ON r.habitacion_id = h.id
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                WHERE r.id = %s AND r.estado = 'completada' AND r.total > 0
            """, (reserva_id,))
    
            data = cursor.fetchone()

            if not data:
                messagebox.showerror("Error", "La reserva no está completada o no tiene total calculado")
                return

        # Asegurarse que el total es un float
            total = float(data['total'])
        # Generar número de factura
            numero_factura = f"FACT-{reserva_id:04d}"

        # Insertar en BD
            cursor.execute("""
                INSERT INTO facturas (reserva_id, numero_factura, total, estado)
                VALUES (%s, %s, %s, 'emitida')
            """, (reserva_id, numero_factura, data['total']))
            connection.commit()

        # Generar PDF
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, f'Factura {numero_factura}', 0, 1)
            pdf.set_font('Arial', '', 12)
            pdf.cell(0, 10, f'Cliente: {data["nombre"]} {data["apellido"]}', 0, 1)
            pdf.cell(0, 10, f'Email: {data["email"]}', 0, 1)
            pdf.cell(0, 10, f'Habitación: {data["numero"]} ({data["tipo"]})', 0, 1)
            pdf.cell(0, 10, f'Fechas: {data["fecha_entrada"]} a {data["fecha_salida"]}', 0, 1)
            pdf.cell(0, 10, f'Total: ${data["total"]:.2f}', 0, 1)

        # Guardar PDF
            os.makedirs("facturas", exist_ok=True)
            filename = f"facturas/{numero_factura}.pdf"
            pdf.output(filename)
        
        # Abrir PDF
            if platform.system() == "Windows":
                os.startfile(filename)
            elif platform.system() == "Darwin":
                subprocess.call(["open", filename])
            else:
                subprocess.call(["xdg-open", filename])

            messagebox.showinfo("Éxito", f"Factura {numero_factura} generada")
            popup.destroy()
            self.cargar_facturas_db()

        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error", f"No se pudo generar factura: {str(e)}")
        finally:
            cursor.close()
            connection.close()
    def generar_factura(self):
        """Mostrar formulario para generar nueva factura"""
        popup = tk.Toplevel(self)
        popup.title("Generar Factura")
        popup.geometry("600x500")
        
        ttk.Label(popup, text="Generar Nueva Factura", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(popup)
        form_frame.pack(pady=10, padx=20, fill='both')
        
        # Variables para los campos
        self.reserva_factura_var = tk.StringVar()
        
        # Campos del formulario
        ttk.Label(form_frame, text="Reserva:").grid(row=0, column=0, sticky='w', pady=5)
        
        # Obtener lista de reservas facturables
        reservas = self.obtener_reservas_facturables()
        ttk.Combobox(form_frame, textvariable=self.reserva_factura_var, values=reservas).grid(row=0, column=1, sticky='ew', padx=5)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Botones
        btn_frame = ttk.Frame(popup)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Generar", command=lambda: self.guardar_factura_db(popup)).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=popup.destroy).pack(side='left', padx=10)

    def obtener_reservas_facturables(self):
        """Obtener lista de reservas que pueden facturarse"""
        connection = self.db.create_connection()
        if not connection:
            return []

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT r.id, c.nombre || ' ' || c.apellido as cliente, h.numero as habitacion,
                       r.fecha_entrada, r.fecha_salida, r.total
                FROM reservas r
                JOIN clientes c ON r.cliente_id = c.id
                JOIN habitaciones h ON r.habitacion_id = h.id
                WHERE r.estado = 'completada'
                AND NOT EXISTS (SELECT 1 FROM facturas f WHERE f.reserva_id = r.id)
                ORDER BY r.fecha_entrada DESC
            """)
            reservas = cursor.fetchall()
            return [f"{r['id']} - {r['cliente']} (Hab. {r['habitacion']})" for r in reservas]
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar reservas:\n{e}")
            return []
        finally:
            cursor.close()
            connection.close()


    def ver_facturas(self):
        selected = self.facturas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione una factura para ver detalles")
            return
        
        factura_id = self.facturas_tree.item(selected)['values'][0]
        
        # Mostrar detalles de factura en una nueva ventana
        popup = tk.Toplevel(self)
        popup.title("Detalles de Factura")
        popup.geometry("600x400")
        
        ttk.Label(popup, text=f"Detalles de Factura ID: {factura_id}", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        # Obtener detalles de la factura
        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT f.numero_factura, f.fecha_emision, f.subtotal, f.impuestos, f.total, f.estado,
                       c.nombre || ' ' || c.apellido as cliente, c.documento,
                       h.numero as habitacion, r.fecha_entrada, r.fecha_salida
                FROM facturas f
                JOIN reservas r ON f.reserva_id = r.id
                JOIN clientes c ON r.cliente_id = c.id
                JOIN habitaciones h ON r.habitacion_id = h.id
                WHERE f.id = %s
            """, (factura_id,))
            
            factura = cursor.fetchone()
            
            if not factura:
                messagebox.showerror("Error", "Factura no encontrada")
                popup.destroy()
                return
            
            # Mostrar detalles
            detalles_frame = ttk.Frame(popup)
            detalles_frame.pack(pady=10, padx=20, fill='both')
            
            # Información de la factura
            ttk.Label(detalles_frame, text=f"N° Factura: {factura['numero_factura']}", font=('Segoe UI', 12)).grid(row=0, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"Fecha: {factura['fecha_emision'].strftime('%Y-%m-%d')}", font=('Segoe UI', 12)).grid(row=1, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"Estado: {factura['estado']}", font=('Segoe UI', 12)).grid(row=2, column=0, sticky='w', pady=5)
            
            # Información del cliente
            ttk.Label(detalles_frame, text="Cliente:", font=('Segoe UI', 12, 'bold')).grid(row=3, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"{factura['cliente']} (Doc: {factura['documento']})", font=('Segoe UI', 12)).grid(row=4, column=0, sticky='w', pady=5)
            
            # Información de la reserva
            ttk.Label(detalles_frame, text="Reserva:", font=('Segoe UI', 12, 'bold')).grid(row=5, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, 
                     text=f"Hab. {factura['habitacion']} del {factura['fecha_entrada'].strftime('%Y-%m-%d')} al {factura['fecha_salida'].strftime('%Y-%m-%d')}", 
                     font=('Segoe UI', 12)).grid(row=6, column=0, sticky='w', pady=5)
            
            # Totales
            ttk.Label(detalles_frame, text="Subtotal:", font=('Segoe UI', 12)).grid(row=7, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"${factura['subtotal'] if factura['subtotal'] else '0.00'}", font=('Segoe UI', 12)).grid(row=7, column=1, sticky='w', pady=5)
            
            ttk.Label(detalles_frame, text="Impuestos:", font=('Segoe UI', 12)).grid(row=8, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"${factura['impuestos'] if factura['impuestos'] else '0.00'}", font=('Segoe UI', 12)).grid(row=8, column=1, sticky='w', pady=5)
            
            ttk.Label(detalles_frame, text="Total:", font=('Segoe UI', 12, 'bold')).grid(row=9, column=0, sticky='w', pady=5)
            ttk.Label(detalles_frame, text=f"${factura['total'] if factura['total'] else '0.00'}", font=('Segoe UI', 12, 'bold')).grid(row=9, column=1, sticky='w', pady=5)
            
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar detalles de factura:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def historial_pagos(self):
        """Mostrar historial de pagos"""
        popup = tk.Toplevel(self)
        popup.title("Historial de Pagos")
        popup.geometry("800x500")
        
        ttk.Label(popup, text="Historial de Pagos", font=('Segoe UI', 14, 'bold')).pack(pady=10)
        
        # Treeview para mostrar pagos
        columns = ('id', 'fecha', 'reserva', 'cliente', 'monto', 'metodo')
        pagos_tree = ttk.Treeview(popup, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        pagos_tree.heading('id', text='ID')
        pagos_tree.heading('fecha', text='Fecha')
        pagos_tree.heading('reserva', text='Reserva')
        pagos_tree.heading('cliente', text='Cliente')
        pagos_tree.heading('monto', text='Monto')
        pagos_tree.heading('metodo', text='Método')
        
        pagos_tree.column('id', width=50, anchor='center')
        pagos_tree.column('fecha', width=100, anchor='center')
        pagos_tree.column('reserva', width=80, anchor='center')
        pagos_tree.column('cliente', width=150)
        pagos_tree.column('monto', width=80, anchor='center')
        pagos_tree.column('metodo', width=100, anchor='center')
        
        pagos_tree.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(popup, orient='vertical', command=pagos_tree.yview)
        scrollbar.pack(side='right', fill='y')
        pagos_tree.configure(yscrollcommand=scrollbar.set)
        
        # Cargar historial de pagos
        connection = self.db.create_connection()
        if not connection:
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT p.id, p.fecha_pago, r.id as reserva_id, 
                       c.nombre || ' ' || c.apellido as cliente,
                       p.monto, p.metodo_pago
                FROM pagos p
                JOIN reservas r ON p.reserva_id = r.id
                JOIN clientes c ON r.cliente_id = c.id
                ORDER BY p.fecha_pago DESC
            """)
            
            pagos = cursor.fetchall()
            
            for pago in pagos:
                pagos_tree.insert('', 'end', values=(
                    pago['id'],
                    pago['fecha_pago'].strftime('%Y-%m-%d'),
                    pago['reserva_id'],
                    pago['cliente'],
                    f"${pago['monto']}",
                    pago['metodo_pago']
                ))
                
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar pagos:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def show_datos_facturacion(self):
        """Vista de datos para facturación"""
        self.clear_content()
        
        # Frame principal
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Datos para Facturación", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=10, sticky='w')
        
        # Formulario de datos fiscales
        form_frame = ttk.Frame(main_frame)
        form_frame.grid(row=1, column=0, columnspan=2, sticky='nsew', pady=10, padx=20)
        
        # Cargar configuración existente
        config = self.load_hotel_config() or {}
        
        # Campos del formulario
        ttk.Label(form_frame, text="Razón Social:").grid(row=0, column=0, sticky='w', pady=5)
        self.razon_social_var = tk.StringVar(value=config.get('nombre_hotel', ''))
        ttk.Entry(form_frame, textvariable=self.razon_social_var, width=40).grid(row=0, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="RFC:").grid(row=1, column=0, sticky='w', pady=5)
        self.rfc_var = tk.StringVar(value=config.get('rfc', ''))
        ttk.Entry(form_frame, textvariable=self.rfc_var, width=40).grid(row=1, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Dirección Fiscal:").grid(row=2, column=0, sticky='w', pady=5)
        self.direccion_fiscal_var = tk.StringVar(value=config.get('direccion', ''))
        ttk.Entry(form_frame, textvariable=self.direccion_fiscal_var, width=40).grid(row=2, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Regimen Fiscal:").grid(row=3, column=0, sticky='w', pady=5)
        self.regimen_var = tk.StringVar(value=config.get('regimen_fiscal', 'Régimen General'))
        ttk.Combobox(form_frame, textvariable=self.regimen_var, 
                    values=['Régimen General', 'Régimen Simplificado']).grid(row=3, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Domicilio Fiscal:").grid(row=4, column=0, sticky='w', pady=5)
        self.domicilio_var = tk.StringVar(value=config.get('domicilio_fiscal', ''))
        ttk.Entry(form_frame, textvariable=self.domicilio_var, width=40).grid(row=4, column=1, sticky='ew', padx=5)
        
        ttk.Label(form_frame, text="Certificado Digital:").grid(row=5, column=0, sticky='w', pady=5)
        ttk.Button(form_frame, text="Seleccionar Archivo").grid(row=5, column=1, sticky='w', padx=5)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Botón guardar
        ttk.Button(main_frame, text="Guardar Configuración", command=self.guardar_config_facturacion).grid(row=2, column=0, columnspan=2, pady=20)

    def guardar_config_facturacion(self):
        """Guardar configuración de facturación en la base de datos"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor()
        try:
            if self.hotel_config:
                # Actualizar configuración existente
                cursor.execute("""
                    UPDATE hotel_config 
                    SET nombre_hotel=%s, direccion=%s, rfc=%s, regimen_fiscal=%s, domicilio_fiscal=%s
                    WHERE id=%s
                """, (
                    self.razon_social_var.get(),
                    self.direccion_fiscal_var.get(),
                    self.rfc_var.get(),
                    self.regimen_var.get(),
                    self.domicilio_var.get(),
                    self.hotel_config['id']
                ))
            else:
                # Insertar nueva configuración
                cursor.execute("""
                    INSERT INTO hotel_config (nombre_hotel, direccion, rfc, regimen_fiscal, domicilio_fiscal)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    self.razon_social_var.get(),
                    self.direccion_fiscal_var.get(),
                    self.rfc_var.get(),
                    self.regimen_var.get(),
                    self.domicilio_var.get()
                ))

            connection.commit()
            messagebox.showinfo("Éxito", "Configuración de facturación guardada correctamente")
            self.hotel_config = self.load_hotel_config()
        except Exception as e:
            connection.rollback()
            messagebox.showerror("Error BD", f"No se pudo guardar configuración:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def show_reportes(self):
        """Vista de reportes"""
        self.clear_content()
        
        # Frame principal
        main_frame = ttk.Frame(self.content)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        ttk.Label(main_frame, text="Reportes", font=('Segoe UI', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=10, sticky='w')
        
        # Opciones de reportes
        reportes_frame = ttk.Frame(main_frame)
        reportes_frame.grid(row=1, column=0, sticky='nsew', pady=10, padx=20)
        
        reportes = [
            ("Ocupación por Fechas", self.reporte_ocupacion),
            ("Ingresos por Período", self.reporte_ingresos),
            ("Clientes Frecuentes", self.reporte_clientes_frecuentes),
            ("Habitaciones Más Reservadas", self.reporte_habitaciones_populares),
            ("Estado de Reservas", self.reporte_estado_reservas),
        ]
        
        for i, (texto, comando) in enumerate(reportes):
            ttk.Button(reportes_frame, text=texto, command=comando).grid(row=i, column=0, sticky='ew', pady=5)
        
        # Área de visualización de reportes
        self.reporte_text = tk.Text(main_frame, height=20, width=60)
        self.reporte_text.grid(row=1, column=1, sticky='nsew', pady=10, padx=20)
        
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=self.reporte_text.yview)
        scrollbar.grid(row=1, column=2, sticky='ns')
        self.reporte_text.configure(yscrollcommand=scrollbar.set)
        
        # Configurar grid
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        reportes_frame.columnconfigure(0, weight=1)

    def reporte_ocupacion(self):
        """Generar reporte de ocupación por fechas"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT fecha_entrada::date as fecha, 
                       COUNT(*) as reservas,
                       (COUNT(*) * 100.0 / (SELECT COUNT(*) FROM habitaciones)) as porcentaje
                FROM reservas
                WHERE estado != 'cancelada'
                GROUP BY fecha_entrada::date
                ORDER BY fecha_entrada::date
            """)
            
            resultados = cursor.fetchall()
            
            self.reporte_text.config(state='normal')
            self.reporte_text.delete('1.0', 'end')
            self.reporte_text.insert('1.0', "=== Reporte de Ocupación por Fechas ===\n\n")
            self.reporte_text.insert('end', "Fecha         Reservas  Ocupación\n")
            self.reporte_text.insert('end', "------------------------------------\n")
            
            total_reservas = 0
            total_porcentaje = 0
            num_dias = len(resultados)
            
            for res in resultados:
                self.reporte_text.insert('end', 
                    f"{res['fecha']}  {res['reservas']:>4}      {res['porcentaje']:>5.1f}%\n")
                total_reservas += res['reservas']
                total_porcentaje += res['porcentaje']
            
            if num_dias > 0:
                self.reporte_text.insert('end', "\n")
                self.reporte_text.insert('end', 
                    f"Promedio diario: {total_porcentaje/num_dias:.1f}%\n")
            
            self.reporte_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al generar reporte:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def reporte_ingresos(self):
        """Generar reporte de ingresos por período"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT DATE_TRUNC('month', fecha_emision) as mes,
                       SUM(total) as ingresos,
                       COUNT(*) as facturas
                FROM facturas
                GROUP BY DATE_TRUNC('month', fecha_emision)
                ORDER BY DATE_TRUNC('month', fecha_emision) DESC
            """)
            
            resultados = cursor.fetchall()
            
            self.reporte_text.config(state='normal')
            self.reporte_text.delete('1.0', 'end')
            self.reporte_text.insert('1.0', "=== Reporte de Ingresos por Período ===\n\n")
            self.reporte_text.insert('end', "Mes          Facturas  Ingresos\n")
            self.reporte_text.insert('end', "------------------------------------\n")
            
            total_ingresos = 0
            total_facturas = 0
            
            for res in resultados:
                mes = res['mes'].strftime('%Y-%m')
                self.reporte_text.insert('end', 
                    f"{mes}  {res['facturas']:>4}      ${res['ingresos']:>10.2f}\n")
                total_ingresos += res['ingresos'] if res['ingresos'] else 0
                total_facturas += res['facturas']
            
            self.reporte_text.insert('end', "\n")
            self.reporte_text.insert('end', 
                f"Total: {total_facturas} facturas, ${total_ingresos:.2f}\n")
            
            self.reporte_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al generar reporte:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def reporte_clientes_frecuentes(self):
        """Generar reporte de clientes frecuentes"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT c.id, c.nombre || ' ' || c.apellido as cliente,
                       COUNT(r.id) as reservas,
                       SUM(r.total) as gasto_total
                FROM clientes c
                JOIN reservas r ON c.id = r.cliente_id
                WHERE r.estado != 'cancelada'
                GROUP BY c.id, c.nombre, c.apellido
                ORDER BY COUNT(r.id) DESC
                LIMIT 10
            """)
            
            resultados = cursor.fetchall()
            
            self.reporte_text.config(state='normal')
            self.reporte_text.delete('1.0', 'end')
            self.reporte_text.insert('1.0', "=== Clientes Más Frecuentes ===\n\n")
            self.reporte_text.insert('end', "Cliente                     Reservas  Gasto Total\n")
            self.reporte_text.insert('end', "------------------------------------------------\n")
            
            for res in resultados:
                self.reporte_text.insert('end', 
                    f"{res['cliente'][:25]:<25}  {res['reservas']:>4}      ${res['gasto_total']:>10.2f}\n")
            
            self.reporte_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al generar reporte:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def reporte_habitaciones_populares(self):
        """Generar reporte de habitaciones más reservadas"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT h.numero, t.nombre as tipo,
                       COUNT(r.id) as reservas,
                       SUM(r.total) as ingresos
                FROM habitaciones h
                JOIN tipos_habitacion t ON h.tipo_id = t.id
                JOIN reservas r ON h.id = r.habitacion_id
                WHERE r.estado != 'cancelada'
                GROUP BY h.numero, t.nombre
                ORDER BY COUNT(r.id) DESC
                LIMIT 10
            """)
            
            resultados = cursor.fetchall()
            
            self.reporte_text.config(state='normal')
            self.reporte_text.delete('1.0', 'end')
            self.reporte_text.insert('1.0', "=== Habitaciones Más Reservadas ===\n\n")
            self.reporte_text.insert('end', "Habitación  Tipo           Reservas  Ingresos\n")
            self.reporte_text.insert('end', "---------------------------------------------\n")
            
            for res in resultados:
                self.reporte_text.insert('end', 
                    f"{res['numero']:>4}       {res['tipo'][:12]:<12}  {res['reservas']:>4}      ${res['ingresos']:>10.2f}\n")
            
            self.reporte_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al generar reporte:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def reporte_estado_reservas(self):
        """Generar reporte de estado de reservas"""
        connection = self.db.create_connection()
        if not connection:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos")
            return

        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT estado, COUNT(*) as cantidad, SUM(total) as ingresos
                FROM reservas
                GROUP BY estado
                ORDER BY COUNT(*) DESC
            """)
            
            resultados = cursor.fetchall()
            
            self.reporte_text.config(state='normal')
            self.reporte_text.delete('1.0', 'end')
            self.reporte_text.insert('1.0', "=== Estado de Reservas ===\n\n")
            self.reporte_text.insert('end', "Estado        Cantidad  Ingresos\n")
            self.reporte_text.insert('end', "--------------------------------\n")
            
            total_reservas = 0
            total_ingresos = 0
            
            for res in resultados:
                self.reporte_text.insert('end', 
                    f"{res['estado']:<12}  {res['cantidad']:>4}      ${res['ingresos'] if res['ingresos'] else '0.00':>10}\n")
                total_reservas += res['cantidad']
                total_ingresos += res['ingresos'] if res['ingresos'] else 0
            
            self.reporte_text.insert('end', "\n")
            self.reporte_text.insert('end', 
                f"Total: {total_reservas} reservas, ${total_ingresos:.2f}\n")
            
            self.reporte_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al generar reporte:\n{e}")
        finally:
            cursor.close()
            connection.close()

    def show_configuracion(self):
        """Mostrar vista de configuración del hotel"""
        self.clear_content()
        ttk.Label(self.content, text="Configuración Básica del Hotel", font=('Segoe UI', 16, 'bold')).pack(pady=10)

        frm = ttk.Frame(self.content)
        frm.pack(pady=10, padx=20, fill='x')

        config = self.load_hotel_config() or {}
        precios = self._obtener_precios_actuales()
        self.nombre_var = tk.StringVar(value=config.get('nombre_hotel', ''))
        self.direccion_var = tk.StringVar(value=config.get('direccion', ''))
        self.telefono_var = tk.StringVar(value=config.get('telefono', ''))
        self.email_var = tk.StringVar(value=config.get('email', ''))

        self.precio_individual_var = tk.StringVar(value=precios.get('Individual', '50.00'))
        self.precio_doble_var = tk.StringVar(value=precios.get('Doble', '75.00'))
        self.precio_suite_var = tk.StringVar(value=precios.get('Suite', '120.00'))

        # Campos
        ttk.Label(frm, text="Nombre del hotel:").grid(row=0, column=0, sticky='w', pady=5)
        ttk.Entry(frm, textvariable=self.nombre_var, width=40).grid(row=0, column=1, sticky='ew')

        ttk.Label(frm, text="Dirección:").grid(row=1, column=0, sticky='w', pady=5)
        ttk.Entry(frm, textvariable=self.direccion_var, width=40).grid(row=1, column=1, sticky='ew')

        ttk.Label(frm, text="Teléfono:").grid(row=2, column=0, sticky='w', pady=5)
        ttk.Entry(frm, textvariable=self.telefono_var, width=40).grid(row=2, column=1, sticky='ew')

        ttk.Label(frm, text="Correo electrónico:").grid(row=3, column=0, sticky='w', pady=5)
        ttk.Entry(frm, textvariable=self.email_var, width=40).grid(row=3, column=1, sticky='ew')

        ttk.Separator(frm, orient='horizontal').grid(row=4, column=0, columnspan=2, pady=10, sticky='ew')

        ttk.Label(frm, text="Precios de Habitaciones:", font=('Arial', 14, 'bold')).grid(row=5, column=0, sticky='w', pady=5)
    
        ttk.Label(frm, text="Individual:").grid(row=6, column=0, sticky='w', padx=20)
        ttk.Entry(frm, textvariable=self.precio_individual_var, width=10).grid(row=6, column=1, sticky='w')
    
        ttk.Label(frm, text="Doble:").grid(row=7, column=0, sticky='w', padx=20)
        ttk.Entry(frm, textvariable=self.precio_doble_var, width=10).grid(row=7, column=1, sticky='w')

        ttk.Label(frm, text="Suite:").grid(row=8, column=0, sticky='w', padx=20)
        ttk.Entry(frm, textvariable=self.precio_suite_var, width=10).grid(row=8, column=1, sticky='w')

        frm.columnconfigure(1, weight=1)

        # Botón guardar
        ttk.Button(self.content, text="Guardar Todo", command=self._guardar_todo).pack(pady=15)


if __name__ == "__main__":
    # Iniciar con la ventana de login
    login_app = LoginWindow()
    login_app.run()