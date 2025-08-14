import customtkinter as ctk
from dataBase import DatabaseManager

class LoginWindow:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Sistema de Gestión Hotelera - Login")
        self.window.geometry("450x600")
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
        dashboard.run()
    
    def run(self):
        """Ejecutar la aplicación"""
        self.window.mainloop()

if __name__ == "__main__":
    app = LoginWindow()
    app.run()