
import os

import pytest

from database.database import get_connection


@pytest.fixture
def test_db():
    database_name = os.getenv("DB_NAME")

    if database_name != "python_user_management_test":
        pytest.fail(
            "Тесты можно запускать только на "
            "python_user_management_test"
        )

    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute("DELETE FROM users")

    yield
