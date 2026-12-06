
from services.auth_service import authenticate_user
from services.user_service import (
    create_user,
    get_user_by_login,
    unblock_user,
)


def test_successful_authentication(test_db):
    create_user(
        "auth_user",
        "Secret123",
        "Пользователь",
    )

    status, user, message = authenticate_user(
        "auth_user",
        "Secret123",
        True,
    )

    assert status == "SUCCESS"
    assert user is not None
    assert user["role"] == "Пользователь"


def test_wrong_password(test_db):
    create_user(
        "wrong_password_user",
        "Secret123",
        "Пользователь",
    )

    status, user, message = authenticate_user(
        "wrong_password_user",
        "WrongPassword",
        True,
    )

    assert status == "INVALID_CREDENTIALS"
    assert user is None


def test_block_after_three_attempts(test_db):
    create_user(
        "lock_user",
        "Secret123",
        "Пользователь",
    )

    for _ in range(3):
        status, user, message = authenticate_user(
            "lock_user",
            "WrongPassword",
            True,
        )

    user = get_user_by_login("lock_user")

    assert user["failed_attempts"] == 3
    assert user["is_blocked"] is True


def test_login_after_unblock(test_db):
    create_user(
        "unblock_login_user",
        "Secret123",
        "Пользователь",
    )

    user = get_user_by_login("unblock_login_user")

    from database.database import get_connection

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

    unblock_user(user["id"])

    status, authenticated_user, message = authenticate_user(
        "unblock_login_user",
        "Secret123",
        True,
    )

    assert status == "SUCCESS"
    assert authenticated_user is not None
