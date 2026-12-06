import hashlib
import hmac
import secrets

import psycopg

from database.database import get_connection

ALLOWED_ROLES = ("Администратор", "Пользователь")


# Создание хеша пароля
def hash_password(password):
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200_000
    )

    return salt.hex() + "$" + digest.hex()


# Получение пользователя по логину
def get_user_by_login(login):
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                SELECT id, login, password_hash,
                       role, is_blocked, failed_attempts
                FROM users
                WHERE login = %s
                """,
            (login,)
        )

        return cursor.fetchone()


# Получение пользователя по ID
def get_user_by_id(user_id):
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                SELECT id, login, password_hash,
                       role, is_blocked, failed_attempts
                FROM users
                WHERE id = %s
                """,
            (user_id,)
        )

        return cursor.fetchone()


# Получение всех пользователей
def get_all_users():
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                SELECT id, login, password_hash,
                       role, is_blocked, failed_attempts
                FROM users
                ORDER BY id
                """
        )

        return cursor.fetchall()


# Создание нового пользователя
def create_user(login, password, role):
    login = login.strip()

    if not login or not password:
        raise ValueError("Логин и пароль обязательны.")

    if len(login) > 50:
        raise ValueError("Логин не должен превышать 50 символов.")

    if role not in ALLOWED_ROLES:
        raise ValueError("Указана недопустимая роль.")

    password_hash = hash_password(password)

    try:
        with get_connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                    INSERT INTO users (login, password_hash, role)
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                (login, password_hash, role)
            )

            return cursor.fetchone()["id"]

    except psycopg.errors.UniqueViolation:
        return None


# Изменение логина и роли пользователя
def update_user(user_id, login, role):
    login = login.strip()

    if not login or len(login) > 50:
        raise ValueError("Проверьте логин.")

    if role not in ALLOWED_ROLES:
        raise ValueError("Указана недопустимая роль.")

    try:
        with get_connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                    UPDATE users
                    SET login = %s, role = %s
                    WHERE id = %s
                    """,
                (login, role, user_id)
            )

            return cursor.rowcount > 0

    except psycopg.errors.UniqueViolation:
        return False


# Изменение состояния блокировки пользователя
def set_block_state(user_id, is_blocked, failed_attempts):
    if not isinstance(is_blocked, bool):
        raise ValueError("is_blocked должен быть True или False.")

    if not isinstance(failed_attempts, int):
        raise ValueError("Количество попыток должно быть целым числом.")

    if not 0 <= failed_attempts <= 3:
        raise ValueError("Количество попыток должно быть от 0 до 3.")

    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                UPDATE users
                SET is_blocked = %s,
                    failed_attempts = %s
                WHERE id = %s
                """,
            (is_blocked, failed_attempts, user_id)
        )

        return cursor.rowcount > 0


def verify_password(password, stored_hash):
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)

        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            200_000
        )

        return hmac.compare_digest(
            digest.hex(),
            digest_hex
        )

    except (ValueError, TypeError):
        return False


def register_failed_attempt(user_id):
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                UPDATE users
                SET failed_attempts = LEAST(failed_attempts + 1, 3),
                    is_blocked = (failed_attempts + 1 >= 3)
                WHERE id = %s
                RETURNING failed_attempts, is_blocked
                """,
            (user_id,)
        )

        return cursor.fetchone()


def reset_failed_attempts(user_id):
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                UPDATE users
                SET failed_attempts = 0
                WHERE id = %s
                """,
            (user_id,)
        )

def get_all_users():
    """Возвращает список всех пользователей."""
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                SELECT id, login, role, is_blocked, failed_attempts
                FROM users
                ORDER BY id
                """
        )
        return cursor.fetchall()


def create_user(login, password, role):
    """Создаёт нового пользователя."""
    login = login.strip()

    if not login or not password:
        return False, "Заполните все обязательные поля."

    if role not in ("Администратор", "Пользователь"):
        return False, "Указана недопустимая роль."

    try:
        existing_user = get_user_by_login(login)

        if existing_user is not None:
            return False, "Пользователь с указанным логином уже существует"

        password_hash = hash_password(password)

        with get_connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                    INSERT INTO users
                        (login, password_hash, role)
                    VALUES (%s, %s, %s)
                    RETURNING id, login, role
                    """,
                (login, password_hash, role),
            )
            user = cursor.fetchone()

        return True, f"Пользователь {user['login']} успешно добавлен."

    except psycopg.errors.UniqueViolation:
        return False, "Пользователь с указанным логином уже существует"

    except psycopg.Error as error:
        return False, f"Ошибка PostgreSQL: {error}"


def update_user(user_id, new_login, new_role):
    """Изменяет логин и роль пользователя."""
    new_login = new_login.strip()

    if not new_login:
        return False, "Логин не может быть пустым."

    if new_role not in ("Администратор", "Пользователь"):
        return False, "Указана недопустимая роль."

    try:
        with get_connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                    SELECT id
                    FROM users
                    WHERE login = %s AND id <> %s
                    """,
                (new_login, user_id),
            )

            if cursor.fetchone() is not None:
                return False, (
                    "Пользователь с указанным логином уже существует"
                )

            cursor.execute(
                """
                    UPDATE users
                    SET login = %s,
                        role = %s
                    WHERE id = %s
                    RETURNING id, login, role
                    """,
                (new_login, new_role, user_id),
            )

            user = cursor.fetchone()

            if user is None:
                return False, "Пользователь не найден."

        return True, "Данные пользователя успешно изменены."

    except psycopg.errors.UniqueViolation:
        return False, "Пользователь с указанным логином уже существует"

    except psycopg.Error as error:
        return False, f"Ошибка PostgreSQL: {error}"


def unblock_user(user_id):
    """Снимает блокировку и сбрасывает счётчик ошибок."""
    try:
        with get_connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                    UPDATE users
                    SET is_blocked = FALSE,
                        failed_attempts = 0
                    WHERE id = %s
                    RETURNING id, login, is_blocked, failed_attempts
                    """,
                (user_id,),
            )

            user = cursor.fetchone()

            if user is None:
                return False, "Пользователь не найден."

        return True, "Пользователь успешно разблокирован."

    except psycopg.Error as error:
        return False, f"Ошибка PostgreSQL: {error}"
