
from services.user_service import (
    create_user,
    get_user_by_login,
    unblock_user,
    update_user,
)


def test_create_user_success(test_db):
    success, message = create_user(
        "new_user",
        "Secret123",
        "Пользователь",
    )

    assert success is True

    user = get_user_by_login("new_user")

    assert user is not None
    assert user["role"] == "Пользователь"


def test_duplicate_login(test_db):
    create_user(
        "duplicate_user",
        "Secret123",
        "Пользователь",
    )

    success, message = create_user(
        "duplicate_user",
        "OtherSecret123",
        "Пользователь",
    )

    assert success is False
    assert "уже существует" in message


def test_update_user(test_db):
    create_user(
        "old_login",
        "Secret123",
        "Пользователь",
    )

    user = get_user_by_login("old_login")

    success, message = update_user(
        user["id"],
        "new_login",
        "Администратор",
    )

    assert success is True

    updated_user = get_user_by_login("new_login")

    assert updated_user is not None
    assert updated_user["role"] == "Администратор"


def test_unblock_user(test_db):
    create_user(
        "blocked_user",
        "Secret123",
        "Пользователь",
    )

    user = get_user_by_login("blocked_user")

    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            """
                UPDATE users
                SET is_blocked = TRUE,
                    failed_attempts = 3
                WHERE id = %s
                """,
            (user["id"],),
        )

    success, message = unblock_user(user["id"])

    assert success is True

    updated_user = get_user_by_login("blocked_user")

    assert updated_user["is_blocked"] is False
    assert updated_user["failed_attempts"] == 0


from database.database import get_connection
