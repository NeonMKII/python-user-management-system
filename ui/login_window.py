
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from services.auth_service import authenticate_user
from ui.captcha_widget import CaptchaWidget


class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success

        self.root.title("Авторизация")
        self.root.geometry("430x650")
        self.root.resizable(False, False)

        self.frame = tk.Frame(root, padx=20, pady=15)
        self.frame.pack(fill="both", expand=True)

        title = tk.Label(
            self.frame,
            text="АВТОРИЗАЦИЯ",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        tk.Label(self.frame, text="Логин").pack()

        self.login_entry = tk.Entry(
            self.frame,
            width=30
        )
        self.login_entry.pack(pady=5)

        tk.Label(self.frame, text="Пароль").pack()

        self.password_entry = tk.Entry(
            self.frame,
            width=30,
            show="*"
        )
        self.password_entry.pack(pady=5)

        tk.Label(
            self.frame,
            text="Соберите CAPTCHA: меняйте плитки местами"
        ).pack(pady=10)

        image_path = (
            Path(__file__).resolve().parents[1]
            / "assets"
            / "captcha.jpg"
        )

        self.captcha_puzzle = CaptchaWidget(
            self.frame,
            image_path
        )
        self.captcha_puzzle.pack(pady=10)

        self.login_button = tk.Button(
            self.frame,
            text="Войти",
            width=20,
            command=self.on_login
        )
        self.login_button.pack(pady=15)

        self.status_label = tk.Label(
            self.frame,
            text="Проверка данных через PostgreSQL"
        )
        self.status_label.pack(pady=5)

    def on_login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get()

        if not login or not password:
            messagebox.showwarning(
                "Предупреждение",
                "Заполните обязательные поля Логин и Пароль."
            )
            return

        captcha_ok = self.captcha_puzzle.is_solved()
        print("CAPTCHA решена:", captcha_ok)

        self.login_button.config(state="disabled")
        self.status_label.config(text="Проверка данных...")

        try:
            status, user, message = authenticate_user(
                login,
                password,
                captcha_ok
            )

            if status == "SUCCESS":
                messagebox.showinfo(
                    "Успешная авторизация",
                    message
                )

                self.on_success(user)

            elif status == "BLOCKED":
                messagebox.showerror(
                    "Блокировка",
                    message
                )

            elif status == "VALIDATION_ERROR":
                messagebox.showwarning(
                    "Предупреждение",
                    message
                )

            else:
                messagebox.showerror(
                    "Ошибка авторизации",
                    message
                )

                self.captcha_puzzle.reset()

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                "Не удалось выполнить авторизацию.\n"
                "Проверьте подключение к PostgreSQL.\n\n"
                f"Подробности: {error}"
            )

        finally:
            try:
                self.login_button.config(state="normal")
                self.status_label.config(
                    text="Проверка данных через PostgreSQL"
                )
            except tk.TclError:
                pass
