
import tkinter as tk
from tkinter import messagebox, ttk

from services.user_service import create_user, update_user


class UserForm:
    def __init__(self, parent, refresh_callback, user=None):
        self.parent = parent
        self.refresh_callback = refresh_callback
        self.user = user

        self.window = tk.Toplevel(parent)
        self.window.title(
            "Изменение пользователя" if user else "Добавление пользователя"
        )
        self.window.geometry("400x300")
        self.window.resizable(False, False)

        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(main_frame, text="Логин:").pack(anchor="w")

        self.login_entry = ttk.Entry(main_frame, width=35)
        self.login_entry.pack(fill="x", pady=5)

        if self.user:
            self.login_entry.insert(0, self.user["login"])

        self.password_entry = None

        if not self.user:
            ttk.Label(main_frame, text="Пароль:").pack(anchor="w")

            self.password_entry = ttk.Entry(
                main_frame,
                width=35,
                show="*",
            )
            self.password_entry.pack(fill="x", pady=5)

        ttk.Label(main_frame, text="Роль:").pack(anchor="w")

        self.role_combobox = ttk.Combobox(
            main_frame,
            values=("Администратор", "Пользователь"),
            state="readonly",
        )
        self.role_combobox.pack(fill="x", pady=5)

        if self.user:
            self.role_combobox.set(self.user["role"])
        else:
            self.role_combobox.set("Пользователь")

        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x", pady=20)

        self.save_button = ttk.Button(
            buttons_frame,
            text="Сохранить",
            command=self.save_user,
        )
        self.save_button.pack(side="left", expand=True)

        self.cancel_button = ttk.Button(
            buttons_frame,
            text="Отмена",
            command=self.window.destroy,
        )
        self.cancel_button.pack(side="right", expand=True)

    def save_user(self):
        login = self.login_entry.get().strip()
        role = self.role_combobox.get()

        if not login:
            messagebox.showwarning(
                "Предупреждение",
                "Введите логин.",
                parent=self.window,
            )
            return

        if not role:
            messagebox.showwarning(
                "Предупреждение",
                "Выберите роль.",
                parent=self.window,
            )
            return

        if self.user:
            success, message = update_user(
                self.user["id"],
                login,
                role,
            )
        else:
            password = self.password_entry.get()

            if not password:
                messagebox.showwarning(
                    "Предупреждение",
                    "Введите пароль.",
                    parent=self.window,
                )
                return

            success, message = create_user(
                login,
                password,
                role,
            )

        if success:
            messagebox.showinfo(
                "Успех",
                message,
                parent=self.window,
            )
            self.refresh_callback()
            self.window.destroy()
        else:
            messagebox.showerror(
                "Ошибка",
                message,
                parent=self.window,
            )
