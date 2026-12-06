
from database.database import get_connection
from services.user_service import (
    create_user,
    get_user_by_login,
    unblock_user,
    update_user,
)


def test_create_user_success(test_db):
    user_id = create_user(
        "new_user",
        "Secret123",
        "Пользователь",
    )

    assert isinstance(user_id, int)

    user = get_user_by_login("new_user")

    assert user is not None
    assert user["id"] == user_id
    assert user["role"] == "Пользователь"


def test_duplicate_login(test_db):
    first_user_id = create_user(
        "duplicate_user",
        "Secret123",
        "Пользователь",
    )

    assert isinstance(first_user_id, int)

    second_user_id = create_user(
        "duplicate_user",
        "OtherSecret123",
        "Пользователь",
    )

    assert second_user_id is None

    user = get_user_by_login("duplicate_user")
    assert user is not None


def test_update_user(test_db):
    create_user(
        "old_login",
        "Secret123",
        "Пользователь",
    )

    user = get_user_by_login("old_login")
    assert user is not None

    success = update_user(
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
    assert user is not None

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
    assert "разблокирован" in message.lower()

    updated_user = get_user_by_login("blocked_user")

    assert updated_user is not None
    assert updated_user["is_blocked"] is False
    assert updated_user["failed_attempts"] == 0
