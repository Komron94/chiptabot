# ChiptaBot kod arxitekturasi

[Futbol chiptalari boti TZ](futbol-chipta-boti-tz.md)dagi talablar uchun bitta `chiptabot` Python paketi ishlatiladi. Boshlang‘ich stack — Python 3.11+, aiogram 3, PostgreSQL, SQLAlchemy 2 async (`asyncpg`) va Alembic. Telegram bot mahalliy muhitda polling bilan ishlaydi. To‘lov va Telegram webhooklari, Mini App hamda xodim interfeyslariga FastAPI qo‘shiladi. Ular buyurtma va bandlashni bir xil servis orqali bajaradi. [aiogram polling](https://docs.aiogram.dev/en/latest/dispatcher/long_polling.html) · [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html) · [Alembic](https://alembic.sqlalchemy.org/en/latest/tutorial.html)

## Papkalar va fayllar

Quyidagi tuzilma bosqichma-bosqich yaratiladi. `api/`, `payments/`, `worker.py` va `web/` o‘z funksiyasi amalga oshirilganda qo‘shiladi.

```text
chiptabot/                          ← loyiha ildizi
├── .env                            ← lokal maxfiy qiymatlar, Git'da kuzatilmaydi
├── .env.example                    ← o‘zgaruvchi nomlari va namuna qiymatlar
├── .gitignore                      ← .env, .venv va lokal artefaktlar
├── pyproject.toml                  ← Python paketi, bog‘liqliklar va test sozlamalari
├── alembic.ini
├── migrations/                     ← PostgreSQL sxemasi versiyalari
│   ├── env.py
│   └── versions/
├── scripts/
│   └── seed_demo.py                ← lokal test uchrashuvi, sektor va joylar
├── tests/                          ← servis va PostgreSQL integratsiya sinovlari
├── docs/                           ← TZ va arxitektura
├── web/                            ← keyingi bosqichda Mini App, admin va skaner
└── chiptabot/                      ← ichki Python paketi
    ├── __init__.py
    ├── config.py                   ← muhit o‘zgaruvchilarini o‘qish va tekshirish
    ├── database.py                 ← async engine va sessiya fabrikasi
    ├── models.py                   ← SQLAlchemy jadval modellari va DB cheklovlari
    ├── schemas.py                  ← Pydantic so‘rov va javob ma’lumotlari
    ├── crud.py                     ← PostgreSQL so‘rovlari va qator qulflari
    ├── service.py                  ← band_qil, buyurtma holati, QR amallari
    ├── worker.py                   ← muddati o‘tgan bandlar, outbox va qayta urinishlar
    ├── bot/
    │   ├── __init__.py
    │   ├── __main__.py             ← python -m chiptabot.bot
    │   ├── main.py                 ← build_router, dispatcher va lokal polling
    │   ├── start.py                ← /start, O‘yinlar, Chiptalarim va Yordam menyusi
    │   ├── ui.py                   ← klaviaturalar va callback ma’lumotlari
    │   ├── catalog.py              ← o‘yin, sektor, tur, qator va joy tanlash
    │   ├── booking.py              ← band, yakuniy summa va to‘lovga o‘tish
    │   └── tickets.py              ← xaridorning buyurtmasi va QR chiptalari
    ├── api/
    │   ├── __init__.py
    │   ├── main.py                 ← FastAPI ilovasi, /health va routerlarni ulash
    │   ├── buyer.py                ← Mini App sessiyasi, katalog, band va chiptalar
    │   ├── webhooks.py             ← Telegram va PSP uchun alohida endpointlar
    │   └── staff.py                ← admin, moliya va darvoza API marshrutlari
    └── payments/
        ├── __init__.py
        ├── provider.py             ← provayder interfeysi, to‘lov va qaytarim amallari
        └── sandbox.py              ← development/test uchun boshqariladigan adapter
```

`payments/`ga Payme yoki CLICK uchun shartnoma va sandbox tanlangach bitta real adapter qo‘shiladi. `web/`da TZdagi Mini App va xodim ekranlari React + TypeScript’da qurilishi mumkin. Ular Python API bilan OpenAPI orqali ishlaydi va alohida frontend bog‘liqliklariga ega.

## Mas’uliyat chegaralari

| Qism | Qoidalar |
| --- | --- |
| `config.py` | `.env`ni mahalliy ishlash uchun Pydantic Settings orqali o‘qiydi. Production’da qiymatlar muhit yoki secret store orqali beriladi. `.env.example`ga faqat bo‘sh yoki xavfsiz namuna qiymatlar yoziladi. [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) |
| `database.py`, `models.py`, `migrations/` | `database.py` ulanish va sessiyani beradi. `models.py`da jadval va cheklovlar, `migrations/`da sxema o‘zgarishlari bo‘ladi. PostgreSQL sxemasi `alembic upgrade head` bilan yangilanadi. |
| `crud.py` va `service.py` | `crud.py`ga joriy `AsyncSession` beriladi. U so‘rov va kerakli qulflashni bajaradi. Tranzaksiyani `service.py` ochadi va yakunlaydi. Bitta amal uchun bitta sessiya ishlatiladi. Parallel amallar o‘z sessiyasiga ega. |
| `bot/` | Handler callback yoki xabarni o‘qiydi, servisni chaqiradi va javobni `ui.py` orqali chiqaradi. Narx, limit va inventar serverdan olinadi. `build_router()` polling va webhook kirish nuqtalari uchun bir xil router tarkibini hosil qiladi. [aiogram Router](https://docs.aiogram.dev/en/latest/dispatcher/router.html) |
| `api/` va `payments/` | HTTP handlerlar autentifikatsiya, format va ruxsatni tekshiradi. Checkout, tashqi provayder holati va qaytarim adapter orqali yuradi. To‘lov va chipta holatini servis PostgreSQL tranzaksiyasida o‘zgartiradi. |
| `worker.py` | Har safar joriy DB holatini tekshiradi. Qayta urinishda ayni hodisa identifikatori ishlatiladi. Checkout muddati tugaganda faol yoki noaniq PSP urinishi bo‘lsa bandni saqlaydi. |

`bot/data.py`dagi so‘rovlar uchun mavjud `crud.py` va `service.py` ishlatiladi. `/start` kodi `bot/start.py`da bitta kirish nuqtasiga ega. Tanlov bosqichlarini eslab qolish uchun FSM ishlatilishi mumkin, tasdiqlangan band esa PostgreSQL’da saqlanadi. Yetkazib berish manzili maydoni chipta oqimidan chiqariladi. Telefon yoki ism faqat tasdiqlangan biznes yoki fiskal talab bo‘lsa qo‘shiladi.

Band yaratishda joy va kvota bitta tranzaksiyada tekshiriladi, narx buyurtmaga saqlanadi. Botdagi tasdiqlash tugmasi har bir xarid tanlovi uchun barqaror so‘rov identifikatorini yuboradi. Takror bosilganda servis xaridor va shu identifikator bo‘yicha avvalgi buyurtmani qaytaradi. To‘lovda provayder tasdig‘idan so‘ng buyurtma, inventar, QR, reyestr va outbox yoziladi. Skaner bitta QR’ni atomar ravishda ishlatilgan holatga o‘tkazadi. PSP va Telegram HTTP chaqiruvlari tranzaksiya tashqarisida bajariladi. [PostgreSQL qator qulflari](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-ROWS)

## Ishga tushirish nuqtalari

Mahalliy PostgreSQL’da `DATABASE_URL`ga mos bo‘sh baza va foydalanuvchi yarating. `.env` fayliga `BotFather` bergan test tokenini kiriting. Virtual muhitni faollashtirgach quyidagi buyruqlardan foydalaning.

| Muhit | Buyruq yoki jarayon |
| --- | --- |
| Lokal Python | Virtual muhitda `python -m pip install -e .`. |
| Lokal DB | `alembic upgrade head`, keyin `python scripts/seed_demo.py`. |
| Lokal Telegram | `python -m chiptabot.bot`. Alohida test bot tokeni bilan bitta polling jarayoni. |
| API | `python -m uvicorn chiptabot.api.main:create_app --factory`. HTTPS deploy’da Telegram va PSP webhooklari o‘z endpointlariga ulanadi. Ayni Telegram tokeni uchun webhook faol bo‘lganda polling o‘chiriladi. [aiogram webhook](https://docs.aiogram.dev/en/latest/dispatcher/webhook.html) · [FastAPI server](https://fastapi.tiangolo.com/deployment/manually/) |
| Worker | `python -m chiptabot.worker`. API va botdan alohida jarayon, ayni paket va baza. |

Sinov to‘lovi uchun development muhitida `QR_SECRET`ga kamida 32 baytli tasodifiy qiymat bering va `SANDBOX_ENABLED=true` qiling. Shunda band oynasida `Test to‘lovini tasdiqlash` tugmasi chiqadi. Mini App sessiya almashinuvi uchun `SESSION_SECRET` ham sozlanadi. Imzolangan sandbox webhooki va darvoza API’si mos ravishda `SANDBOX_WEBHOOK_SECRET`, `SANDBOX_STAFF_TOKEN` va `SANDBOX_MATCH_ID` bilan yoqiladi.

PostgreSQL sinovlarini staging yoki savdo bazasidan ajratilgan, migratsiya qilingan test bazasida bajaring. `CHIPTABOT_TEST_DATABASE_URL`ni o‘sha bazaga yo‘naltirib, `python -m pytest -q` buyrug‘ini ishga tushiring.

## Birinchi ishlaydigan bosqich

**`/start → O‘yinlar → sektor → joy → Band qilish`.** Bitta test o‘yini, bitta raqamlangan sektor, ikkita joy va bitta namunaviy tarif bilan boshlanadi.

1. `pyproject.toml`, `.gitignore`, `.env.example`, `config.py`, PostgreSQL va Alembic poydevorini yaratish. Test uchrashuvini `seed_demo.py` yuklaydi.
2. `bot/start.py`, `bot/catalog.py`, `bot/booking.py` va `service.py`dagi `band_qil()`ni ulash. Xaridor o‘yin va joyni tanlaydi, backend yakuniy narx va band muddatini hisoblaydi.
3. PostgreSQL integratsiya sinovida oxirgi joyga turli xaridorlardan parallel band so‘rovlari yuboriladi. Bitta so‘rov muvaffaqiyatli bo‘lishi, takror so‘rov yangi band yaratmasligi va eskirgan tarif qayta tasdiqlanishi kerak. TZdagi Q03, Q04 va Q05’ning band qismi.
4. Keyin `api/`, `payments/sandbox.py` va `worker.py` orqali **sinov to‘lovi → `Chiptalarim`dagi QR** bajariladi. Haqiqiy merchant integratsiyasi, Mini App, skaner, moliya va fiskallashtirish TZ bo‘yicha davom etadi.
