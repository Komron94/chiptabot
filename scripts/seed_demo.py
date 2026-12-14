import asyncio
from datetime import UTC, datetime, timedelta

from sqlalchemy.dialects.postgresql import insert

from chiptabot.config import Settings
from chiptabot.database import create_database
from chiptabot.models import Match, Seat, Sector, Tariff


async def seed_demo() -> None:
    settings = Settings()
    if settings.app_env == "production":
        raise SystemExit("Demo ma’lumotlari faqat development yoki test muhitiga yoziladi.")
    engine, sessions = create_database(settings.database_url)
    now = datetime.now(UTC)
    try:
        async with sessions.begin() as db:
            match_id = await db.scalar(insert(Match).values(
                slug="demo-match", title="Demo uchrashuv", stadium="Demo stadion",
                starts_at=now + timedelta(days=7), sale_opens_at=now - timedelta(minutes=1),
                sale_closes_at=now + timedelta(days=7), on_sale=True,
            ).on_conflict_do_nothing(index_elements=[Match.slug]).returning(Match.id))
            if match_id is None:
                print("Demo uchrashuv mavjud.")
                return
            sector = Sector(match_id=match_id, code="A1", name="Sharq", gate="A")
            db.add(sector)
            await db.flush()
            db.add_all([
                Seat(sector_id=sector.id, row=1, number=1),
                Seat(sector_id=sector.id, row=1, number=2),
                Tariff(sector_id=sector.id, ticket_type="Oddiy", amount_minor=5_000_000, version=1),
            ])
        print(f"Demo uchrashuv ID: {match_id}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_demo())
