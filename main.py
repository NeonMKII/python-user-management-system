
import tkinter as tk

from ui.login_window import LoginWindow
from ui.user_window import UserWindow
from ui.admin_window import AdminWindow


def open_role_window(root, user):
    # Удаляем элементы формы входа.
    for widget in root.winfo_children():
        widget.destroy()

    # Открываем окно в зависимости от роли из PostgreSQL.
    if user["role"] == "Администратор":
        AdminWindow(root, user)

    elif user["role"] == "Пользователь":
        UserWindow(root, user)

    else:
        root.destroy()


def main():
    root = tk.Tk()

    LoginWindow(
        root,
        lambda user: open_role_window(root, user)
    )

    root.mainloop()


if __name__ == "__main__":
    main()
