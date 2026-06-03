import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager

class LoginWindow(tk.Toplevel):
    def __init__(self, parent: tk.Tk, db: DatabaseManager, on_success_callback):
        super().__init__(parent)
        self.db = db
        self.on_success = on_success_callback
        
        self.title("Login / Register")
        self.geometry("400x350")
        self.configure(bg="#f4f7fb")
        self.resizable(False, False)
        
        # If the user closes the login window, exit the whole application
        self.protocol("WM_DELETE_WINDOW", parent.destroy)
        
        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self, text="Welcome to Flashcard Vocab", 
            bg="#f4f7fb", fg="#111827", font=("Segoe UI", 16, "bold")
        ).pack(pady=(30, 20))

        form = tk.Frame(self, bg="#f4f7fb")
        form.pack(fill="x", padx=40)

        tk.Label(form, text="Username", bg="#f4f7fb", fg="#111827", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.username_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.username_var, font=("Segoe UI", 10)).pack(fill="x", pady=(5, 15))

        tk.Label(form, text="Password", bg="#f4f7fb", fg="#111827", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.password_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.password_var, show="*", font=("Segoe UI", 10)).pack(fill="x", pady=(5, 25))

        btn_frame = tk.Frame(self, bg="#f4f7fb")
        btn_frame.pack(fill="x", padx=40)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Auth.TButton", font=("Segoe UI", 10, "bold"), padding=8)

        ttk.Button(btn_frame, text="Login", style="Auth.TButton", command=self._login_user).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ttk.Button(btn_frame, text="Register", style="Auth.TButton", command=self._register_user).pack(side="left", fill="x", expand=True, padx=(5, 0))

    def _validate_auth_input(self) -> bool:
        user = self.username_var.get().strip()
        pwd = self.password_var.get().strip()
        
        if not user or not pwd:
            messagebox.showwarning("Validation Error", "Username and password cannot be empty.", parent=self)
            return False
        if len(user) < 3 or len(pwd) < 4:
            messagebox.showwarning("Validation Error", "Username must be >= 3 chars and password >= 4 chars.", parent=self)
            return False
        return True

    def _login_user(self):
        if not self._validate_auth_input():
            return
            
        user_id = self.db.authenticate(self.username_var.get().strip(), self.password_var.get().strip())
        if user_id:
            # Trigger the callback to launch the main app
            self.on_success(user_id) 
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.", parent=self)

    def _register_user(self):
        if not self._validate_auth_input():
            return
            
        success = self.db.create_user(self.username_var.get().strip(), self.password_var.get().strip())
        if success:
            messagebox.showinfo("Success", "Account created successfully. You can now log in.", parent=self)
        else:
            messagebox.showerror("Error", "Username already exists.", parent=self)