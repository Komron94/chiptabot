"""Create the local ChiptaBot database and apply its Alembic migrations."""

import asyncio
import os
from pathlib import Path
from secrets import token_urlsafe
from tkinter import Tk, simpledialog

import asyncpg
from alembic import command
from alembic.config import Config
from dotenv import dotenv_values, set_key
from sqlalchemy.engine import URL, make_url

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"
DATABASE = "chiptabot"
ROLE = "chiptabot"
HOST = "127.0.0.1"
PORT = 5432


async def setup_database(admin_password: str) -> str:
    admin = await asyncpg.connect(host=HOST, port=PORT, user="postgres", password=admin_password, database="postgres")
    try:
        await admin.execute("SELECT pg_advisory_lock(7203432541210647171)")
        dotenv = dotenv_values(ENV_FILE)
        local_url = make_url(dotenv.get("DATABASE_URL") or f"postgresql+asyncpg://{HOST}:{PORT}/{DATABASE}")
        if (
            os.environ.get("APP_ENV", dotenv.get("APP_ENV", "development")) != "development"
            or local_url.host not in {"127.0.0.1", "localhost"}
            or local_url.port not in {None, PORT}
            or local_url.database != DATABASE
            or local_url.username not in {None, ROLE}
        ):
            raise RuntimeError(".env mahalliy chiptabot development bazasiga mos bo‘lishi kerak.")
        owner = await admin.fetchval(
            "SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = $1", DATABASE,
        )
        if owner is not None and owner != ROLE:
            raise RuntimeError("chiptabot bazasi boshqa foydalanuvchiga tegishli. Baza egasi saqlandi.")

        role_exists = await admin.fetchval("SELECT EXISTS (SELECT FROM pg_roles WHERE rolname = $1)", ROLE)
        password = local_url.password
        if not role_exists and (password is None or len(password) < 32):
            password = token_urlsafe(32)
        if not password:
            raise RuntimeError("Mavjud chiptabot foydalanuvchisining parolini .env fayliga kiriting.")

        application_url = URL.create(
            "postgresql+asyncpg", username=ROLE, password=password, host=HOST, port=PORT, database=DATABASE,
        ).render_as_string(hide_password=False)
        if not role_exists:
            # Persist the role password before creating it so partial setup can be retried.
            set_key(ENV_FILE, "DATABASE_URL", application_url, quote_mode="never")
            quoted_password = await admin.fetchval("SELECT quote_literal($1::text)", password)
            await admin.execute(f"CREATE ROLE chiptabot LOGIN PASSWORD {quoted_password}")

        if owner is None:
            await admin.execute("CREATE DATABASE chiptabot OWNER chiptabot")
    finally:
        await admin.close()

    try:
        connection = await asyncpg.connect(host=HOST, port=PORT, user=ROLE, password=password, database=DATABASE)
    except asyncpg.InvalidPasswordError as error:
        raise RuntimeError("Mavjud chiptabot foydalanuvchisining parolini .env faylida tekshiring.") from error
    await connection.close()
    set_key(ENV_FILE, "DATABASE_URL", application_url, quote_mode="never")
    return application_url


def main() -> None:
    dialog = Tk()
    dialog.withdraw()
    try:
        password = simpledialog.askstring(
            "ChiptaBot PostgreSQL", "Mahalliy postgres foydalanuvchisining parolini kiriting.",
            show="*", parent=dialog,
        )
    finally:
        dialog.destroy()
    if not password:
        return

    try:
        database_url = asyncio.run(setup_database(password))
    except asyncpg.InvalidPasswordError:
        raise SystemExit("PostgreSQL postgres parolini qabul qilmadi.") from None
    except asyncpg.PostgresError as error:
        raise SystemExit(f"PostgreSQL sozlash amali bajarilmadi ({type(error).__name__}).") from None
    except (OSError, RuntimeError) as error:
        raise SystemExit(str(error)) from None

    os.environ["DATABASE_URL"] = database_url
    os.chdir(ROOT)
    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    print("ChiptaBot PostgreSQL bazasi va jadvallari tayyor.")


if __name__ == "__main__":
    main()
