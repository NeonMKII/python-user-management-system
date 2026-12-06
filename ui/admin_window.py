from tkinter import messagebox, ttk

import psycopg2

from services.user_service import (
    get_all_users,
    unblock_user,
)
from ui.user_form import UserForm


class AdminWindow:
    def __init__(self, root):
        self.root = root

        self.root.title("Панель администратора")
        self.root.geometry("850x500")
        self.root.resizable(True, True)

        self.selected_user_id = None

        self.create_widgets()
        self.refresh_users()

    def create_widgets(self):
        # Заголовок окна.
        title_label = ttk.Label(
            self.root,
            text="Управление пользователями",
            font=("Arial", 16, "bold"),
        )
        title_label.pack(pady=15)

        # Столбцы таблицы.
        columns = (
            "id",
            "login",
            "role",
            "status",
            "errors",
        )

        self.users_tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=15,
        )

        # Заголовки столбцов.
        self.users_tree.heading("id", text="ID")
        self.users_tree.heading("login", text="Логин")
        self.users_tree.heading("role", text="Роль")
        self.users_tree.heading("status", text="Статус")
        self.users_tree.heading("errors", text="Ошибки")

        # Ширина столбцов.
        self.users_tree.column(
            "id", width=60, anchor="center"
        )
        self.users_tree.column(
            "login", width=180
        )
        self.users_tree.column(
            "role", width=160
        )
        self.users_tree.column(
            "status", width=140
        )
        self.users_tree.column(
            "errors", width=100, anchor="center"
        )

        self.users_tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10,
        )

        # Обработка выбора пользователя.
        self.users_tree.bind(
            "<<TreeviewSelect>>",
            self.on_user_select,
        )

        # Панель кнопок.
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(pady=15)

        self.add_user_button = ttk.Button(
            buttons_frame,
            text="Добавить",
            command=self.add_user,
        )
        self.add_user_button.pack(
            side="left",
            padx=5,
        )

        self.edit_user_button = ttk.Button(
            buttons_frame,
            text="Изменить",
            command=self.edit_user,
        )
        self.edit_user_button.pack(
            side="left",
            padx=5,
        )

        self.unblock_button = ttk.Button(
            buttons_frame,
            text="Разблокировать",
            command=self.unblock_selected_user,
        )
        self.unblock_button.pack(
            side="left",
            padx=5,
        )

        self.refresh_button = ttk.Button(
            buttons_frame,
            text="Обновить",
            command=self.refresh_users,
        )
        self.refresh_button.pack(
            side="left",
            padx=5,
        )

    def on_user_select(self, event=None):
        """Сохраняет ID выбранного пользователя."""

        selected = self.users_tree.selection()

        if not selected:
            self.selected_user_id = None
            return

        values = self.users_tree.item(
            selected[0],
            "values",
        )

        self.selected_user_id = int(values[0])

    def get_selected_user_id(self):
        """Возвращает ID выбранного пользователя."""

        selected = self.users_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Предупреждение",
                "Выберите пользователя в таблице и повторите действие",
            )
            return None

        values = self.users_tree.item(
            selected[0],
            "values",
        )

        return int(values[0])

    def refresh_users(self):
        """Загружает пользователей из PostgreSQL."""

        try:
            # Очищаем таблицу.
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)

            self.selected_user_id = None

            # Получаем список пользователей.
            users = get_all_users()

            # Заполняем таблицу.
            for user in users:
                status = (
                    "Заблокирован"
                    if user["is_blocked"]
                    else "Активен"
                )

                self.users_tree.insert(
                    "",
                    "end",
                    values=(
                        user["id"],
                        user["login"],
                        user["role"],
                        status,
                        user["failed_attempts"],
                    ),
                )

        except (psycopg2.Error, ValueError) as error:  # перехватываем ошибки БД и валидации
            messagebox.showerror(
                "Ошибка", 
                f"Не удалось загрузить пользователей:\n{error}"
            )

    def add_user(self):
        """Открывает форму добавления пользователя."""

        UserForm(
            self.root,
            self.refresh_users,
        )

    def edit_user(self):
        """Открывает форму редактирования пользователя."""

        user_id = self.get_selected_user_id()

        if user_id is None:
            return

        try:
            users = get_all_users()

            user = next(
                (
                    item
                    for item in users
                    if item["id"] == user_id
                ),
                None,
            )

            if user is None:
                messagebox.showerror(
                    "Ошибка",
                    "Пользователь не найден.",
                )
                return

            UserForm(
                self.root,
                self.refresh_users,
                user=user,
            )

        except Exception as error: # noqa: BLE001
            messagebox.showerror(
                "Ошибка",
                f"Не удалось открыть пользователя:\n{error}",
            )

    def unblock_selected_user(self):
        """Разблокирует выбранного пользователя."""

        user_id = self.get_selected_user_id()

        if user_id is None:
            return

        try:
            success, message = unblock_user(user_id)

            if success:
                messagebox.showinfo(
                    "Успех",
                    message,
                )
                self.refresh_users()

            else:
                messagebox.showerror(
                    "Ошибка",
                    message,
                )

        except Exception as error: # noqa: BLE001
            messagebox.showerror(
                "Ошибка",
                f"Не удалось разблокировать пользователя:\n{error}",
            )
