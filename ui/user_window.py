
import tkinter as tk


class UserWindow:
    def __init__(self, root, user):
        self.root = root

        self.root.title("Окно пользователя")
        self.root.geometry("400x250")

        tk.Label(
            root,
            text="Добро пожаловать!",
            font=("Arial", 18, "bold")
        ).pack(pady=30)

        tk.Label(
            root,
            text=f"Логин: {user['login']}"
        ).pack(pady=5)

        tk.Label(
            root,
            text="Роль: Пользователь"
        ).pack(pady=5)
