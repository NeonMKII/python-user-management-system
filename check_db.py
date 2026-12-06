import psycopg

from services.user_service import (
    create_user,
    get_all_users,
    get_user_by_id,
    get_user_by_login,
    set_block_state,
    update_user,
)

# Тестовый пользователь
login = "lab6_test_user"
password = "TestPassword123!"
role = "Пользователь"


try:
    # Проверяем, существует ли тестовый пользователь
    user = get_user_by_login(login)

    if user is None:
        user_id = create_user(login, password, role)

        if user_id is None:
            print("Не удалось создать пользователя.")
            raise SystemExit

        print("Пользователь успешно создан.")
    else:
        user_id = user["id"]
        print("Тестовый пользователь уже существует.")

    # Проверяем поиск по логину
    print("\nПоиск по логину:")
    print(get_user_by_login(login))

    # Проверяем поиск по ID
    print("\nПоиск по ID:")
    print(get_user_by_id(user_id))

    # Проверяем получение всех пользователей
    print("\nВсе пользователи:")
    print(get_all_users())

    # Проверяем повторное добавление того же логина
    duplicate_result = create_user(
        login,
        password,
        role
    )

    if duplicate_result is None:
        print("\nПроверка дубликата пройдена.")
    else:
        print("\nОшибка: дубликат был добавлен.")

    # Проверяем изменение пользователя
    update_result = update_user(
        user_id,
        login,
        "Администратор"
    )

    print("\nРезультат изменения:", update_result)

    # Проверяем блокировку
    block_result = set_block_state(
        user_id,
        True,
        3
    )

    print("Результат блокировки:", block_result)
except psycopg.Error as error:
        print("Ошибка при работе с базой данных:")
        print(error)
