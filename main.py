
import tkinter as tk
from tkinter import messagebox

from ui.admin_window import AdminWindow
from ui.login_window import LoginWindow
from ui.user_window import UserWindow


def open_role_window(root, user):
    """Открывает окно в соответствии с ролью пользователя."""

    # Удаляем элементы окна авторизации.
    for widget in root.winfo_children():
        widget.destroy()

    # Проверяем роль, полученную из PostgreSQL.
    if user["role"] == "Администратор":
        AdminWindow(root)

    elif user["role"] == "Пользователь":
        UserWindow(root, user)

    else:
        messagebox.showerror(
            "Ошибка",
            "Неизвестная роль пользователя."
        )
        root.destroy()


def main():
    root = tk.Tk()
    root.title("Авторизация")

    LoginWindow(
        root,
        lambda user: open_role_window(root, user)
    )

    root.mainloop()


if __name__ == "__main__":
    main()
