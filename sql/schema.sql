CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL,
    is_blocked BOOLEAN NOT NULL DEFAULT FALSE,
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT chk_role CHECK (
        role IN ('Администратор', 'Пользователь')
    ),
    CONSTRAINT chk_attempts CHECK (
        failed_attempts BETWEEN 0 AND 3
    )
);
