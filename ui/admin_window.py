
import tkinter as tk


class AdminWindow:
    def __init__(self, root, user):
        self.root = root

        self.root.title("Окно администратора")
        self.root.geometry("400x250")

        tk.Label(
            root,
            text="Панель администратора",
            font=("Arial", 18, "bold")
        ).pack(pady=30)

        tk.Label(
            root,
            text=f"Логин: {user['login']}"
        ).pack(pady=5)

        tk.Label(
            root,
            text="Роль: Администратор"
        ).pack(pady=5)
