
from services.user_service import (
    get_user_by_login,
    verify_password,
    register_failed_attempt,
    reset_failed_attempts,
)


INVALID_MESSAGE = (
    "Вы ввели неверный логин или пароль. "
    "Пожалуйста проверьте ещё раз введенные данные"
)

SUCCESS_MESSAGE = "Вы успешно авторизовались"

BLOCKED_MESSAGE = (
    "Вы заблокированы. Обратитесь к администратору"
)


def authenticate_user(login, password, captcha_ok):
    login = login.strip()

    # Проверяем заполнение полей.
    if not login or not password:
        return (
            "VALIDATION_ERROR",
            None,
            "Заполните обязательные поля Логин и Пароль."
        )

    # Ищем пользователя в PostgreSQL.
    user = get_user_by_login(login)

    if user is None:
        print("Пользователь не найден")
        return "INVALID_CREDENTIALS", None, INVALID_MESSAGE

    # Проверяем блокировку.
    if user["is_blocked"]:
        return "BLOCKED", None, BLOCKED_MESSAGE

    # Проверяем пароль.
    password_ok = verify_password(
        password,
        user["password_hash"]
    )

    # Диагностика.
    print("Пароль верный:", password_ok)
    print("CAPTCHA решена:", captcha_ok)

    # Если пароль или CAPTCHA неправильные,
    # регистрируем только одну ошибочную попытку.
    if not password_ok or not captcha_ok:
        state = register_failed_attempt(user["id"])

        if state and state["is_blocked"]:
            return "BLOCKED", None, BLOCKED_MESSAGE

        return "INVALID_CREDENTIALS", None, INVALID_MESSAGE

    # При успешном входе сбрасываем счётчик.
    reset_failed_attempts(user["id"])

    return "SUCCESS", user, SUCCESS_MESSAGE
