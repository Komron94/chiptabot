# Futbol chiptalarini sotish boti — texnik topshiriq

| Xususiyat | Qiymat |
| --- | --- |
| Loyiha | ChiptaBot |
| Versiya | 1.0, ishlab chiqish va kelishuv uchun |
| Sana | 2026-yil 13-dekabr |
| MVP uchun taklif | Telegram bot va Mini App, bitta tashkilotchi, bitta stadion va bitta shartnomalangan to‘lov provayderi |
| Til va hudud | O‘zbekcha interfeys, UZS, `Asia/Tashkent` |

## 1. Maqsad va MVP chegarasi

Xaridor Telegram orqali futbol uchrashuvini topadi, sektori va chipta turini tanlaydi, joyni yoki kerakli miqdorni band qiladi, to‘laydi va har bir chipta uchun kirish QR kodini oladi. Tashkilotchi uchrashuv, narx va kvotani boshqaradi. Moliya xodimi to‘lovlarni, qaytarimlarni, provayder komissiyasini va bankka kelgan mablag‘ni taqqoslaydi. Stadion xodimi darvozada chiptani bir marta ishlatish mumkinligini tekshiradi.

MVP tarkibi: Telegram bot, xarid uchun Mini App, admin panel, bitta provayder, fiskallashtirish bo‘yicha tasdiqlangan integratsiya, elektron chipta, onlayn skaner, refund jarayoni, savdo va tushum hisoboti. Ko‘p stadionli operatsiya, chipta transferi yoki qayta sotish, abonementlar, promo-kodlar va oflayn skanerlash keyingi bosqichga tegishli.

**Xarid yakuni.** Provayder to‘lovni tasdiqladi, buyurtma tasdiqlandi, chiptalar chiqarildi va xaridor ularni `Chiptalarim` bo‘limida ochishi mumkin. Bot xabarining yetkazilishi va fiskal chek holati mustaqil kuzatiladi.

## 2. Rollar va vakolatlar

Bir xodim tasdiqlangan bir nechta rolga ega bo‘lishi mumkin. Backend har bir amal uchun rol va obyekt doirasini tekshiradi.

| Rol | Vakolat |
| --- | --- |
| Xaridor | E’lon qilingan o‘yinlarni ko‘rish, band qilish, to‘lash, o‘z buyurtmasi, chiptasi va chekini ochish, yordamga murojaat qilish |
| Kontent va sotuv operatori | Uchrashuv, sektor, narx, kvota va sotuv oynasini qoralama qilish, ruxsat doirasida nashr qilish, sotuvni pauzaga qo‘yish |
| Moliya operatori | To‘lov va bank solishtiruvini ko‘rish, refund so‘rovini tayyorlash, tafovut uchun ish ochish, hisobot eksport qilish |
| Moliya tasdiqlovchisi | Boshqa foydalanuvchi yaratgan refund va moliyaviy tuzatishni sabab bilan tasdiqlash |
| Stadion nazoratchisi | Faqat biriktirilgan uchrashuv va darvozada QR yoki nazorat kodini tekshirish |
| Yordam operatori | Buyurtma raqami orqali minimal ma’lumotni ko‘rish, tasdiqlangan egaga yetkazishni qayta boshlash, murojaatni yo‘naltirish |
| Administrator | Xodimlarni, rollarni va operatsion sozlamalarni boshqarish, auditni ko‘rish |

## 3. Noldan ishga tushirishgacha

| Bosqich | Ish va chiqish mezoni |
| --- | --- |
| 0. Tashkilotchini tayyorlash | Savdoga vakolat, merchant yuridik shaxsi va hisob raqami, stadionning tasdiqlangan sxemasi, sektor sig‘imi, qator/joy ro‘yxati, darvozalar, imtiyozlar, qaytarish va yordam tartibi olinadi. Biznes egasi 13-bo‘limdagi qarorlarni tasdiqlaydi. |
| 1. Muhit | Repo, `pyproject.toml`, Python ish muhiti, PostgreSQL, Alembic migratsiyalari, CI va dev/staging/prod tayyorlanadi. `BotFather` orqali alohida test va production botlari yaratiladi. Birinchi xarid oqimi test botida polling bilan tekshiriladi. Mini App hamda webhooklar uchun HTTPS va secrets boshqaruvi sozlanadi. |
| 2. Inventar | Admin avval stadion sxemasi versiyasini import qiladi. Takror qator/joy, sig‘im xatosi, biriktirilmagan darvoza yoki tarif topilsa, import/nashr hisobotda ko‘rsatiladi. Test uchrashuvi, narx va kvotalar yaratiladi. |
| 3. Asosiy savdo | Jamoa API shartnomasi va holatlar jadvalini kelishadi. Katalog, sektor/joy tanlash, band, Telegram sessiyasi, to‘lov adapteri, QR va bildirishnomalar staging’da birlashtiriladi. |
| 4. Pul va stadion operatsiyasi | Merchant sandbox, qaytarim, fiskal chek, bank/PSP hisobot importi va darvoza skaneri sinovdan o‘tadi. Moliya va stadion xodimlari rollari bilan mashq qilinadi. |
| 5. Pilot va production | 12-bo‘limdagi qabul sinovlari, yuklama testi, zaxiradan tiklash, staging’dagi to‘liq savdo va merchant ruxsati bilan nazoratli production tranzaksiyasi tekshiriladi. Muvaffaqiyatdan keyin birinchi tadbir uchun cheklangan sotuv ochiladi, kuzatuv navbatchiligi belgilanadi. |

## 4. Uchrashuv, sektor, chipta turi va narx

- **Uchrashuv** tarkibida jamoalar, stadion va sxema versiyasi, boshlanish va sotuv vaqtlari, xarid limiti, amaldagi qaytarish qoidasi hamda nashr holati saqlanadi. Holatlar `DRAFT`, `SCHEDULED`, `ON_SALE`, `PAUSED`, `CLOSED`, `CANCELLED`, `FINISHED`. Sotuvning ochiqligi serverda holat, sotuv oynasi va mavjud inventar asosida aniqlanadi. `SOLD_OUT` katalogda qoldiqdan chiqadigan holat.
- **Sektor** stadiondagi fizik hudud. Kod, nom, sxemadagi belgi, kirish darvozasi, sig‘im va joylashuv rejimi bor. `NUMBERED` sektorida qator va joy sotiladi. `GENERAL_ADMISSION` sektorida miqdor sotiladi. Texnik yoki tashkilotchiga ajratilgan joylar sotiladigan sig‘imdan chiqariladi.
- **Chipta turi** xizmat darajasi. Boshlang‘ich turlar `Oddiy`, `CIP`, `VIP`. Har bir turga yorliq va tasdiqlangan imtiyozlar biriktiriladi. Mos turlar har uchrashuv va sektor uchun sozlanadi.
- **Tarif** `uchrashuv + sektor + chipta turi + versiya` bo‘yicha narxni saqlaydi. Bir kombinatsiya uchun amal qilish vaqtlari to‘qnashmaydi. Xizmat haqi bo‘lsa uning hisoblash qoidasi va versiyasi belgilanadi. Bir xil joy bir nechta tarifda taklif qilinganda umumiy fizik inventar ishlatiladi.
- **Kvota** sektor bo‘yicha sotiladigan umumiy qoldiq va zaruratda tur bo‘yicha yuqori chegaraga ega. Sotilgan va faol band qilingan birliklar tegishli chegaralarga kiradi. Tur kvotalari umumiy fizik limitni chetlab o‘tolmaydi. Operator kvotani sotilgan va faol band qilingan miqdordan pastga tushira olmaydi.

| Sektor | Tur | Birlik narxining namunasi | Ko‘rsatiladigan afzallik namunasi |
| --- | --- | ---: | --- |
| A1, sharq | Oddiy | 50 000 so‘m | Sektor joyi |
| A2, sharq markazi | Oddiy | 70 000 so‘m | Markazga yaqin sektor |
| C1 | CIP | 150 000 so‘m | Alohida kirish, tashkilotchi tasdiqlasa |
| V1 | VIP | 300 000 so‘m | VIP hudud, tashkilotchi tasdiqlasa |

Jadvaldagi narx va imtiyozlar test misollari. Pul qiymatlari PostgreSQL va API’da butun minor birlikda (`amount_minor`, UZS uchun tiyin) saqlanadi. Provayder birliklari adapterda aniq konvertatsiya qilinadi. Masalan, 50 000 so‘m snapshotda `5000000` tiyin. Backend birlik narxi, soni, xizmat haqi, valyuta va yakuniy summani bandga yozadi. Yangi tarif faqat keyingi bandlarga qo‘llanadi. Xaridor banddan oldin ko‘rgan versiya o‘zgarsa, server `PRICE_CHANGED` qaytaradi va Mini App yangi summani qayta tasdiqlatadi.

### Admin orqali nashr qilish

`Stadion sxemasi → Uchrashuv qoralamasi → Sektor/tur/tarif/kvota → Oldindan ko‘rish → Nashr`. Tizim barcha sotiladigan joylar, sig‘im, vaqt oynasi, kamida bitta faol tarif va checkout sozlamasini tekshiradi. Tahrirlar versiya bilan saqlanadi, parallel o‘zgarishda `VERSION_CONFLICT` qaytariladi. Sotuv boshlangan uchrashuvning sektor va joy identifikatorlari saqlanadi. Joy ko‘chirish yoki tadbir bekori alohida operatsiya bo‘lib, ta’sirlangan buyurtmalar va audit yozuvlarini hosil qiladi.

## 5. Xaridor jarayoni va UX/UI

Impeccable’ning **Operate** modeli qo‘llanadi. Mini App bir ustunli mobil xarid oqimiga, admin jadval va filtrlarga, skaner bir qo‘l bilan tez ishlashga moslanadi. Har ekranda bitta asosiy amal. Tanlovdan keyin pastki hududda `Jami` va asosiy tugma ko‘rinadi. Mavjudlik va tur nom, sektor kodi, holat matni va kerakli ikonka bilan ajratiladi. Tizim shriftlari, summalarda bir xil kenglikdagi raqamlar va bitta aksent rang loyiha uchun dastlabki yo‘nalish. Brend va stadion chizmasi tasdiqlangan materiallardan olinadi.

| Qadam | Ekran va xatti-harakat |
| --- | --- |
| 1. Botga kirish | `/start` menyusida `O‘yinlar`, `Chiptalarim`, `Yordam`. Uchrashuv havolasi tegishli o‘yinni ochadi. Bekor qilingan yoki noma’lum havola izoh va ro‘yxatga qaytish imkonini beradi. |
| 2. O‘yinni tanlash | Jamoalar, sana/vaqt, stadion, sotuv holati va mavjud tarifdan boshlang‘ich narx. Sotuv hali ochilmaganida ochilish vaqti, tugaganda esa `Boshqa o‘yinlar`. |
| 3. Sektor va tur | `Xarita` va `Ro‘yxat` bir xil tanlov holatidan foydalanadi. Sektor kodi/nomi, Oddiy/CIP/VIP, narx, mavjudlik va tasdiqlangan imtiyozlar ko‘rinadi. Xarita yuklanmasa ham ro‘yxatdan barcha funksiyalar bajariladi. |
| 4. Joy yoki son | Raqamli sektorda qator va joy, erkin sektorda chipta soni tanlanadi. `Band qilish` bosilganda server narx va qoldiqni tekshiradi. Boshqa xaridor joyni olganida tanlov qisman saqlanadi va mavjud yaqin joylar taklif qilinadi. |
| 5. Buyurtmani tekshirish | Sektor/tur/joy, son, birlik narxi, xizmat haqi, jami, to‘lov provayderi, `To‘lovni boshlash uchun qolgan vaqt` va qaytarish shartlari. Xaridor tanlovni tahrirlashi yoki `To‘lovga o‘tish`ni bosishi mumkin. |
| 6. To‘lov va qaytish | HTTPS provayder sahifasi ochiladi. Telegram’ga qaytganda yoki ilova qayta ochilganda tizim amaldagi buyurtma holatini serverdan oladi. Yangi to‘lov amali faqat backend ruxsat berganda chiqadi. |
| 7. Chiptani olish | To‘lov tasdiqlanib, chipta tayyor bo‘lganda `Chiptani ochish`. Har bir chiptada alohida QR, nazorat kodi, o‘yin, vaqt, joy, darvoza va buyurtma raqami. Fiskal hujjat tayyor bo‘lganida `Chekni ochish`. Bot xabari kelmasa ham chipta `Chiptalarim`da mavjud. |

| Holat | Xaridorga ko‘rinadigan matn va amal |
| --- | --- |
| Joy qolmadi | `Bu joy band bo‘ldi. Boshqa joy tanlang.` → `Joy tanlash` |
| Narx yangilandi | `Narx yangilandi. Yangi summani tekshiring.` → `Buyurtmani tekshirish` |
| Band tugadi, PSP hali qabul qilmagan | `Band muddati tugadi. Sektorni qayta tanlang.` → `Sektor tanlash` |
| PSP to‘lovni qayta ishlayapti yoki javob noaniq | `To‘lov tekshirilmoqda. Yana to‘lov qilmang.` → `Holatni yangilash` |
| Provayder to‘lovni uzil-kesil rad etdi | `To‘lov amalga oshmadi.` → server ruxsatiga ko‘ra `Qayta urinish` yoki `Sektor tanlash` |
| To‘lov tasdiqlandi, chipta yuklanmoqda | `To‘lov tasdiqlandi. Chiptangiz tayyorlanmoqda.` → `Buyurtmani ochish` |
| To‘lov tasdiqlandi, chipta berib bo‘lmadi | `To‘lov qabul qilindi. Buyurtma tekshirilmoqda.` → `Buyurtmani ochish`, yordam va keyinchalik refund holati |
| Aloqa uzildi | `Ulanish yo‘q. Internetga ulang va qayta urinib ko‘ring.` → `Qayta tekshirish` |

Taymer `serverNow` va `expiresAt` asosida hisoblanadi. Provayder to‘lovni qabul qilganidan keyin to‘lov tekshiruvi holati ustun, band taymeri xaridorni takroriy xaridga yo‘naltirmaydi. Taymer har soniyada ekran o‘qigichda e’lon qilinmaydi. Vaqt chegarasi bo‘yicha uzaytirish yoki inventar adolati va provayder kontrakti sababli qo‘llanadigan istisno WCAG 2.2 mezoni bilan dizayn ko‘rigida tekshiriladi.

**Qulaylik va moslashuv.** WCAG 2.2 AA maqsad. Oddiy matn kontrasti kamida 4.5:1. Asosiy sensor tugmalar kamida 44 × 44 CSS px, ko‘rinadigan fokus, semantik yorliqlar, klaviatura, VoiceOver/TalkBack, zoom va reduced motion qo‘llovi. 320 CSS px kenglikda asosiy xarid oqimi gorizontal siljishsiz ishlaydi. Telegram safe-area va barqaror viewport hisobga olinadi. Ochiq/qorong‘i mavzuda holatlar o‘qilishi saqlanadi. [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Telegram Mini Apps](https://core.telegram.org/bots/webapps)

**Xodim interfeyslari.** Narxni o‘zgartirish tasdig‘ida eski/yangi narx, kuchga kirish vaqti va faol bandlar uchun saqlanadigan summa ko‘rinadi. Moliyaviy tafovut detalida dalil, mas’ul va keyingi amal ko‘rinadi. Skanerda natija barqaror joyda matn va ikonka bilan chiqadi, ovoz va vibratsiya yordamchi signal. [Vercel Web Interface Guidelines](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/references/command.md)

## 6. Arxitektura, ma’lumot va API

Backend bitta `chiptabot` Python paketida quriladi. Telegram routerlari uchun aiogram 3, HTTP API uchun FastAPI, baza uchun PostgreSQL va SQLAlchemy async, sxema versiyalari uchun Alembic ishlatiladi. Telegram bot va HTTP API buyurtma hamda band amallarini umumiy servis orqali bajaradi. Mini App va HTTPS xodim interfeyslari uchun React + TypeScript taklif qilinadi. Narx, band, to‘lov, QR va moliya PostgreSQL tranzaksiyalariga asoslanadi. Alohida worker band muddati, outbox, fiskal integratsiya, to‘lov holati va qaytarimni boshqaradi. [Papkalar va ishga tushirish tartibi](kod-arxitekturasi.md)

```mermaid
flowchart LR
  T[Telegram bot] --> S[Umumiy Python servisi]
  U[Mini App, admin va skaner] --> A[FastAPI]
  U -->|To‘lov sahifasi| P[To‘lov provayderi]
  P -->|Tasdiqlangan server so‘rovi| A
  A --> S
  S --> D[(PostgreSQL)]
  W[Worker] -->|Band va outbox| D
  W -->|Holat yoki qaytarim| P
  W -->|Xabar| T
  B[Bank va provayder hisobotlari] -->|Solishtirish| A
```

| Ma’lumot guruhi | Asosiy obyekt va invariantlar |
| --- | --- |
| Stadion va katalog | `stadiums`, `layout_versions`, `sectors`, `seats`, `matches`, `ticket_types`, `price_versions`, `match_sectors`. Sxema versiyasi ichida sektor kodi, sektor ichida qator/joy noyob. |
| Inventar va buyurtma | `match_seats`, `sector_inventory`, `type_quotas`, `orders`, `order_items`, `reservations`. Har o‘yin/joy uchun bitta inventar qatori. Umumiy va tur kvotalari tranzaksiyada yangilanadi. Chiqim va qaytarish balanslari manfiy bo‘la olmaydi. |
| Pul va chek | `payment_attempts`, `provider_events`, `ledger_entries`, `refunds`, `fiscal_receipts`, `settlement_lines`, `reconciliation_cases`. Provayder va merchant doirasida tranzaksiya identifikatorlari noyob. Ledgerda har moliyaviy manba hodisasi bir marta yoziladi. |
| Chipta va operatsiya | `tickets`, `scan_events`, `outbox`, `audit_events`, `staff_assignments`. Har chipta bir buyurtmadagi bitta fizik joy yoki bitta kirish birligiga tegishli. Skaner qabul qilishi har chipta uchun bir marta. |

UTC vaqt saqlanadi, UI’da `Asia/Tashkent` ko‘rsatiladi. Moliya oynalari (`from` kiradi, `to` kirmaydi) Toshkent vaqtidan UTC’ga aniq o‘giriladi. Har ro‘yxat sahifalash oladi. Admin eksporti filtrlar, hisobot turi, vaqt zonasi va generatsiya vaqtini ko‘rsatadi.

| API guruhi | Asosiy shartnoma |
| --- | --- |
| Telegram va sessiya | `POST /webhooks/telegram`, `POST /v1/session/telegram`. Xom `initData` serverda tekshiriladi, keyin qisqa muddatli sessiya beriladi. |
| Katalog va band | `GET /v1/matches`, `GET /v1/matches/{id}`, `GET /v1/matches/{id}/availability`, `POST /v1/orders`. Buyurtma yaratishda `Idempotency-Key`, match ID, versiya, sektor/tur, joy ID yoki son yuboriladi. |
| To‘lov | `POST /v1/orders/{id}/payment-attempts`, `GET /v1/orders/{id}`, `POST /webhooks/payments/{provider}`. Buyer API ruxsat etilgan HTTPS checkout URL yoki kuzatilayotgan urinish holatini beradi. Provider endpoint javobi tegishli adapter protokoliga mos. |
| Chiptalar | `GET /v1/me/orders`, `GET /v1/me/tickets`, `GET /v1/tickets/{id}`, `POST /v1/gate/scans`. Oxirgisi skan ID, uchrashuv/darvoza va QR yoki nazorat kodini oladi. |
| Admin | `/v1/admin/matches`, `/v1/admin/refunds`, `/v1/admin/finance`, `/v1/admin/reconciliation`. Nashr/refund kabi amallar alohida endpoint va auditga ega. |

Buyurtma javobida `orderId`, `status`, `holdStatus`, `paymentStatus`, `ticketStatus`, `serverNow`, `expiresAt`, narx snapshoti va `allowedActions` bor. API pul qiymatini aniq saqlash uchun tiyin miqdorini o‘nlik raqamlardan tuzilgan satrda uzatadi. Xaridor API xatolari UI tarjima qiladigan `code` va yordam uchun `requestId` beradi. Kutilgan kodlar `PRICE_CHANGED`, `INVENTORY_CONFLICT`, `HOLD_EXPIRED`, `PAYMENT_PENDING`, `VERSION_CONFLICT`, `FORBIDDEN`. Bir xil idempotency key bilan boshqa so‘rov mazmuni yuborilganda konflikt qaytariladi. Yo‘l va nomlar OpenAPI’da agentlar kelishgach muzlatiladi.

### Mini App integratsiyasi

- Telegram deep-link parametri marshrut tanlaydi. Identifikatsiya xom `Telegram.WebApp.initData` orqali faqat server tekshiruvidan keyin amalga oshadi. Oddiy brauzerda sessiya talab qiladigan sahifa Telegram’da ochish amalini ko‘rsatadi. [Telegram ma’lumotini tekshirish](https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app)
- Telegram `BackButton`, safe-area va viewport imkoniyatlari feature detection bilan ulanadi, tinglovchilar ekran almashganda tozalanadi. Checkout URL backend allowlistidan keladi. Havola asinxron tayyorlansa, keyingi foydalanuvchi amali bilan `openLink` chaqiriladi. [Telegram Mini Apps API](https://core.telegram.org/bots/webapps)
- To‘lovdan qaytish, Telegram ilovasi qayta faollashishi yoki aloqa tiklanishi tranzaksiya holatini `GET` orqali yangilaydi. Ochiq pending ekranida interval asta uzaytiriladi, ekran yopilganda polling to‘xtaydi. Tarmoq timeoutida bir amal uchun ayni idempotency key bilan qayta yuborish yoki buyurtmani o‘qish ishlatiladi. `Chiptalarim` serverdan tiklanadi.
- Mustaqil ma’lumot so‘rovlari parallel, sessiyaga bog‘liqlari undan keyin. Admin, skaner va katta sxema modullari boshlang‘ich xaridor paketidan ajratiladi. Katalog qoldig‘i band bosqichida qayta tekshiriladi. [Vercel React Best Practices](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices)

## 7. Band, to‘lov va holatlar

### Band qilish

1. Backend uchrashuv ochiqligi, xaridor limiti, tanlovning sektor/turga tegishliligi, narx versiyasi va qoldiqni tekshiradi. Boshlang‘ich taklif bir xaridorga bitta uchrashuvda jami 4 chiptagacha. Limit faol bandlar hamda qaytarilmagan sotuvlarni qamrab oladi va parallel so‘rovlar uchun ham tranzaksiyada himoyalanadi.
2. Raqamli joy `FREE → HELD → SOLD` bo‘yicha boshqariladi. Erkin joylashuvda umumiy sektorda `held + sold ≤ capacity` va tegishli tur kvotasi birgalikda bajariladi. Buyurtmadagi hamma joy bitta tranzaksiyada bandlanadi. Joy va kvotalar barqaror tartibda qulflanadi, tashqi PSP so‘rovlari DB tranzaksiyasi tashqarisida bajariladi. [PostgreSQL qulflash](https://www.postgresql.org/docs/current/explicit-locking.html) · [Supabase PostgreSQL Best Practices](https://github.com/supabase/agent-skills/tree/main/skills/supabase-postgres-best-practices)
3. Taklif etilgan checkout muddati 10 daqiqa. `checkout_expires_at` yangi to‘lov urinishini boshlash va protokol imkon bergan joyda yangi PSP tranzaksiyasini qabul qilish cutoff’i. `payment_resolution_deadline` PSP qabul qilgan operatsiyani kuzatish va eskalatsiya qilish uchun alohida, shartnomaga bog‘liq muddat. Server javobida `expiresAt` shu checkout cutoff’ini anglatadi va `holdStatus` ham qaytariladi.
4. Faol PSP tranzaksiyasi yoki pul yechilishi ehtimoli bor `UNKNOWN` holatida inventar saqlanadi. Terminal natija yoki provayder kafolatlagan bekor qilishdan so‘ng band yechiladi. Provayder javobi noaniq qolsa, worker qayta tekshiradi, muddatdan o‘tganda operatsiya moliyaga eskalatsiya qilinadi. Masalan, Payme `CreateTransaction` tovarni to‘lov yoki bekor qilishgacha bandlash talabini va 12 soatlik provayder timeout’ini hujjatlashtiradi. Qisqa qat’iy bo‘shatish zarur bo‘lsa, PSP imkoniyati savdo ochilishidan oldin tasdiqlanadi. [Payme CreateTransaction](https://developer.help.paycom.uz/metody-merchant-api/createtransaction/)

### To‘lovni tasdiqlash

1. MVP uchun Payme Business yoki CLICK’dan shartnomasi va sandbox sinovi tayyor provayder tanlanadi. Checkout provayder sahifasida ochiladi. Ochiq urinish takror bosilganda ayni urinish qaytariladi. Yangi urinish avvalgisi terminal holatda va buyurtma shartlari hali amal qilganda ochiladi. [Payme Merchant API](https://developer.help.paycom.uz/metody-merchant-api/) · [CLICK hujjatlari](https://docs.click.uz/)
2. Adapter autentifikatsiya, merchant, tranzaksiya va buyurtma mosligi, summa, shartnoma bo‘yicha valyuta hamda holat o‘tishini tekshiradi. Return URL brauzer navigatsiyasi uchun ishlatiladi. `PAID`ga faqat autentifikatsiyalangan provayder amali yoki tasdiqlangan serverdan-serverga natija o‘tkazadi. Sinxron provayder amali uchun muvaffaqiyat javobi DB commit qilingach beriladi. Payme `PerformTransaction` va CLICK bosqichlari amaldagi adapter protokolida aniqlanadi. [Payme PerformTransaction](https://developer.help.paycom.uz/metody-merchant-api/performtransaction/) · [CLICK Shop API](https://docs.click.uz/shop-api/requests)
3. Bitta DB tranzaksiyasi tasdiqlangan pul hodisasini, `PAID` buyurtmani, `SOLD` inventarni, har birlikka bitta chipta yozuvini va outbox vazifasini saqlaydi. Noyob provayder hodisasi va tranzaksiya identifikatorlari, `order_item` ichidagi chipta birligi hamda ledger manbasi takrorni to‘xtatadi. Tashqi xabar/chek jo‘natmalari qayta urinishga chidamli. Telegram yetkazish javobi noaniq bo‘lsa, takror xabar ehtimoli kuzatiladi va barcha xabarlar ayni buyurtmaga ulanadi.
4. Amaldagi PSP urinishi uchun checkout taymeridan keyingi tasdiq band hali ushlab turilganida qabul qilinadi. Band uzil-kesil tugagan va provayder hali pul yechish uchun ruxsat so‘rayotgan bo‘lsa, adapter tegishli rad javobini beradi. Pul avval yechilgani keyin aniqlansa yoki ikkinchi tranzaksiya haqiqatan yechilgan bo‘lsa, haqiqiy tushum ledgerda yoziladi, `PAYMENT_EXCEPTION` ochiladi va qaytarim yoki moliya ko‘rigi boshlanadi. Bu operatsiya boshqa xaridor inventarini o‘zgartirmaydi va ortiqcha chipta chiqarmaydi.

| Obyekt | Asosiy holatlar va o‘tish |
| --- | --- |
| Buyurtma | `HELD → PAYMENT_PENDING → PAID`. Faol PSP tranzaksiyasisiz `EXPIRED` yoki `CANCELLED`. Terminal rad javobidan keyin muddat amal qilsa `HELD`. Banddan tashqari tasdiqlangan pul `PAYMENT_EXCEPTION`. `PAID → REFUND_PENDING → REFUNDED`, refund uzil-kesil rad etilsa ko‘rikdan keyin `PAID`. |
| To‘lov urinishi | `CREATED`, `PENDING`, `UNKNOWN`, `SUCCEEDED`, `FAILED`, `CANCELLED`. `UNKNOWN` qayta tekshiriladi. Pulning qaytarilishi alohida refund yozuvida yuritiladi. |
| Chipta | `ISSUING → ACTIVE → USED`. `ACTIVE → SUSPENDED` qaytarim boshlanganida, tasdiqdan so‘ng `REVOKED`. Ruxsat etilgan, auditlangan tiklashda `SUSPENDED → ACTIVE` mumkin. |
| Fiskal hujjat | `PENDING`, `ISSUED`, `FAILED`. Xato qayta urinish va moliya navbati bilan boshqariladi, xaridorda hujjatning haqiqiy holati ko‘rinadi. |

## 8. Elektron chipta va stadionga kirish

- QR har chipta uchun taxmin qilish qiyin, yuqori entropiyali identifikator. Shaxsiy ma’lumot va to‘lov rekviziti QR ichiga kiritilmaydi. Tekshirish uchun hash, xaridorga qayta ko‘rsatish zarur bo‘lsa shifrlangan qiymat ishlatiladi. QR va nazorat kodi faqat egasiga beriladi. Xaridor havolasi sessiya va egalik tekshiruvini talab qiladi.
- Bot xabarida o‘yin va buyurtma ma’lumoti, `Chiptani ochish` tugmasi va yordam yo‘li bo‘ladi. Chipta ko‘rinishida sana/vaqt, stadion, sektor, tur, qator/joy bo‘lsa, darvoza, QR va qo‘lda tekshirish kodi beriladi. Qayta chiqarishga ruxsat berilsa, eski kod yangisi bilan bir tranzaksiyada bekor qilinadi.
- Skaner xodim sessiyasi va biriktirilgan o‘yin/darvoza bilan ishlaydi. Kamera ruxsati rad etilsa, qo‘lda kiritish ayni server tekshiruvi va limitlardan o‘tadi. O‘yin, darvoza, kirish vaqti va chipta holati tekshiriladi. `ACTIVE → USED` o‘tishi hamda skan audit hodisasi bitta tranzaksiyada bajariladi. Bir xil skan ID takror yuborilsa avvalgi natija qaytariladi.
- Skaner natijalari matn va ikonka bilan ko‘rinadi: `Kirish tasdiqlandi`, `Chipta ishlatilgan`, `Boshqa darvozaga boring`, `Chipta bekor qilingan`, `Tekshiruvda`, `Internet yo‘q. Chipta tekshirilmadi.`. Kamera va aloqa holati doim ko‘rinadi. Tarmoq uzilishi ruxsat natijasini bermaydi. Stadion operatsiya egasi zaxira internet va navbat yo‘naltirish tartibini pilotdan oldin mashq qiladi.

## 9. Tushum nazorati, qaytarim va chek

### Moliyaviy reyestr va dashboard

Ledgerga provayder tasdiqlagan pul yechimi, refund, chargeback, komissiya, settlement va auditlangan tuzatish alohida hodisa sifatida qo‘shiladi. Oldingi yozuv o‘zgarmaydi, tasdiqlangan tuzatish qarshi yozuv bilan kiritiladi. Har yozuvda manba, buyurtma/tranzaksiya ID, butun tiyin miqdori, valyuta, vaqt, sabab va tegishli settlement ma’lumoti saqlanadi. Pul yechilgan, ammo chipta berilmagan buyurtma to‘lov va istisno hisobotida ko‘rinadi. Sotilgan chipta soni faqat chiqarilgan vakolatli chiptalardan hisoblanadi.

| Ko‘rsatkich | Hisoblash yoki manba |
| --- | --- |
| Yalpi tasdiqlangan to‘lov | Davrda provayder tasdiqlagan barcha yechimlar. Sotuvga aylangan va istisnodagi qismi ko‘rinadi. |
| Tasdiqlangan refund va chargeback | Har biri alohida ustun. Bir xil pul chiqimi ikki marta hisoblanmasligi uchun provayder hodisalari tekshiriladi. |
| Komissiya va tuzatishlar | Provayder settlement manbasi, turi va davri. Taxminiy komissiya alohida belgilanadi. |
| PSP orqali kutilayotgan sof hisob-kitob | Tasdiqlangan yechimlar − refund − chargeback − komissiya ± settlement tuzatishlari. Hisob-kitob partiyasi va tarixiy qoldiq alohida ko‘rinadi. |
| Bankka haqiqiy tushum | Bank ko‘chirmasidagi tegishli kelib tushgan kreditlar. PSP tasdiqlagan savdo va PSP payout e’loni mustaqil bosqichlar. |
| Ochiq tafovut | Moslashtirilmagan provayder yoki bank yozuvi, summa/valyuta farqi, ikki marta tushgan yozuv yoki kechikkan settlement. |

Misol. 1 000 000 so‘m tasdiqlangan to‘lov, 100 000 so‘m refund va 20 000 so‘m komissiyada, boshqa hodisalarsiz, kutilayotgan sof hisob-kitob 880 000 so‘m. Bank ko‘chirmasida 860 000 so‘m kirim bo‘lsa, 20 000 so‘mlik tafovut yoki keyingi partiyada kutilayotgan qoldiq dalil asosida belgilanishi kerak.

Dashboard davr, o‘yin, sektor, tur, PSP va holat bo‘yicha filtrlanadi. Sotuv, provayder hisob-kitobi va bank tushumining yangilanish vaqti ko‘rsatiladi. Bank settlement partiyasi bir nechta sektorni qamrasa, sektor bo‘yicha haqiqiy tushum faqat ishonchli satrlar orqali bo‘linadi. Tranzaksiya tafsilotida buyurtma, PSP identifikatori, chek, bank bilan moslik va audit ko‘rinadi. Eksport huquqi, maskalash, davr, filtr va audit saqlanadi.

### Kunlik solishtirish va refund

1. Kunlik solishtirish `ichki ledger ↔ PSP tranzaksiya hisoboti ↔ PSP settlement ↔ bank ko‘chirmasi` bo‘yicha yuradi. Tranzaksiya PSP ID bilan, bank kirimi settlement partiyasi, qiymat sanasi va summa bilan moslashtiriladi. Fayl manbasi va satr identifikatori qayta importda dublikatni oldini oladi. Muammoli yozuvda sabab, mas’ul, dalil, status va yopilgan vaqt saqlanadi. Payme `GetStatement` merchant taqdim etadigan kiruvchi RPC va Payme tranzaksiyasi yaratilgan vaqt bo‘yicha ishlaydi. Bank ko‘chirmasi va settlement fayli alohida olinadi. [Payme GetStatement](https://developer.help.paycom.uz/metody-merchant-api/getstatement/)
2. MVP’da butun buyurtma refund’i provayder imkoniyati va tasdiqlangan siyosat asosida ishlaydi. So‘rovchi va tasdiqlovchi turli xodimlar. Ekranda asos, summa, ta’sirlanadigan chiptalar va qaytarish manbasi ko‘rinadi. Tasdiqlangan refund ishlov berishga kirganda faol QR’lar `SUSPENDED` bo‘ladi. Bir paytda skan va refund bo‘lsa, buyurtma/chipta holatlari umumiy qulf tartibi ostida tekshiriladi. Ishlatilgan chipta istisnosi moliya va tashkilotchi tasdiqlagan tartibga yuboriladi.
3. Refund natijasi PSP orqali qayd etiladi. Muvaffaqiyatda ledger yozuvi qo‘shiladi, chipta bekor qilinadi, fiskal qaytarish hujjati amaldagi tartibga muvofiq chiqariladi. Qayta sotuvga faqat siyosat ruxsat bersa, uchrashuv ochiq va inventar xavfsiz bo‘lsa qaytiladi. Rad javobida sabab va keyingi amal auditga tushadi. Uchrashuv bekor qilinsa, yangi sotuv to‘xtaydi, chiptalar bloklanadi, faol PSP urinishlari yakunigacha kuzatiladi, to‘langan buyurtmalar qaytarim navbatiga tushadi va xaridorlar xabardor qilinadi.
4. Ishga tushirishdan oldin merchant, moliya va yuridik egalar elektron fiskal chekni kim yaratishi, qanday uzatilishi, fiskal xatolar va qaytarish hujjati muddatlarini tasdiqlaydi. Chipta, bank kirimi va fiskal chek mustaqil identifikator va holatga ega. [Lex.uz, VMQ 943-son](https://lex.uz/docs/-4603329) · [CLICK fiskallashtirish hujjatlari](https://docs.click.uz/)

## 10. Xavfsizlik va maxfiylik

| Soha | Talab |
| --- | --- |
| Telegram autentifikatsiyasi | `initData` imzosi va `auth_date` backendda tekshiriladi, eskirgan yoki takror ishlatilgan sessiya almashinuvi siyosat asosida rad qilinadi. Bot webhooki `secret_token` sarlavhasini tekshiradi va `update_id` bo‘yicha dublikatlarni boshqaradi. Bot tokenlari faqat server secret store’da. [Telegram Bot API](https://core.telegram.org/bots/api#setwebhook) |
| Xodimlar va resurslar | Admin va moliya xodimlari uchun MFA. RBAC va har obyektga egalik/assignment tekshiruvi. Refund va moliyaviy tuzatishda ikki xodim tamoyili. Sessiya bekor qilish va rol olib tashlash amali auditlanadi. |
| PSP va karta ma’lumoti | Checkout faqat ruxsatli HTTPS provayder manzilida. Backend callback autentifikatsiyasi PSP protokoliga mos. Karta raqami, CVV va OTP provayder kanalida qoladi. Bot yoki yordam operatori bunday ma’lumotni so‘ramaydi. |
| API va anti-bot | Buyurtma, sessiya, lookup va skan uchun IP hamda foydalanuvchi bo‘yicha chegaralar, buyurtma soni cheklovi, audit va umumiy yuklama cheklovi. Idempotency, server validation, parametrli DB so‘rovlari, CORS/CSP va cookie ishlatilganda CSRF himoyasi. Mazkur nazoratlar checklistda [OWASP ASVS](https://asvs.owasp.org/) bilan xaritalanadi. |
| Ma’lumotni saqlash | Minimal Telegram ID, buyurtma, fiskal va operatsion ma’lumotlar. Telefon yoki boshqa PII faqat hujjatlashtirilgan ehtiyoj bo‘lsa olinadi. Shifrlash, maskalash, maqsad va kirish roli, zaxira nusxasi va o‘chirish muddatlari belgilanadi. Hosting, zaxira, subpudratchi va transchegaraviy ishlovga tegishli talablarni mas’ul taraf amaldagi tahrir bo‘yicha tasdiqlaydi. [Lex.uz, O‘RQ-547](https://lex.uz/docs/-4396419) |
| Audit | Narx/kvota/nashr, xodim roli, refund, skan va hisobot eksportida operator, sabab, obyekt, vaqt, oldingi/yangi qiymat va request ID saqlanadi. Token, xom `initData`, to‘liq QR va maxfiy kalitlar ilova logi, analytics va eksportdan chiqariladi. |

## 11. Ekspluatatsiya va sifat maqsadlari

- **Boshlang‘ich engineering maqsadlari.** Katalog p95 ≤ 500 ms, band yozuvi p95 ≤ 800 ms, skaner p95 ≤ 1 soniya, API mavjudligi sotuv oynalarida oylik 99,9%. PSP tashqi vaqti alohida o‘lchanadi. Har bir chegaraning yuklamasi 13-bo‘limda tasdiqlanadi.
- **Yuklama profili.** Dastlab bitta tadbirda 500 parallel xaridor va 100 parallel band urinishida inventar invariantlari, DB pool, navbat va p95 o‘lchanadi. Kutiladigan eng katta stadion va savdo tezligiga qarab profil yangilanadi.
- **Frontend.** Yetarli dala namunasi bo‘lgach, Mini App asosiy ekranlarida p75 LCP ≤ 2,5 soniya, INP ≤ 200 ms, CLS ≤ 0,1. PSP sahifasi alohida kuzatiladi. [Web Vitals](https://web.dev/articles/vitals)
- **Monitoring.** Katalog va band xatolari, PSP `PENDING` yoshi, callback xatolari, band yechish worker lag’i, outbox, chiptani yetkazish va chek radlari, QR ishlashi, kutilmagan past qoldiq hamda bank tafovuti uchun metrika, alert va mas’ul xodim.
- **Tiklash.** Boshlang‘ich maqsad RPO ≤ 15 daqiqa, RTO ≤ 60 daqiqa. Shifrlangan backup va point-in-time restore, staging’da tiklash mashqi. Restore’dan so‘ng PSP qayta solishtiriladi va worker inventar, ledger, QR hamda fiskal yozuvlarni dublikatlarsiz davom ettiradi.
- **Avariya tartibi.** Operator yangi sotuvni pauza qilishi mumkin. To‘langan buyurtmani ochish, provayder callbacklari, refund, moliyaviy solishtirish va stadion skani uchun mustaqil sog‘lik tekshiruvlari mavjud bo‘ladi.

## 12. Qabul sinovlari

| ID | Sinov | Kutiladigan natija |
| --- | --- | --- |
| Q01 | Stadion sxemasi importi, uchrashuv va Oddiy/CIP/VIP tariflari e’lon qilish | Qoldiq/sig‘im, vaqt yoki tarif xatosida nashr bloklanadi. To‘g‘ri katalog bot va Mini App’da ko‘rinadi. |
| Q02 | `/start` → o‘yin → sektor/tur/joy → checkout → PSP → QR | Egasi `Chiptalarim`da hamma chiptani ochadi. Har birlikda noyob QR, mos narx va to‘lov yozuvi bor. |
| Q03 | Oxirgi joyga 100 parallel band urinish, ulardan ayrimlari turli tarifda | Aynan bitta band. Erkin zonada `held + sold` sig‘imdan oshmaydi, tur va xaridor limiti saqlanadi. |
| Q04 | Narx tahriri va faol band | Faol band snapshoti saqlanadi. Eskirgan katalogdan yangi band urinsa, yangi narx qayta tasdiqlanadi. |
| Q05 | Buyurtma double-tap, PSP takror callbacki, tarmoq timeouti | Bitta band, bitta qabul qilingan to‘lov hodisasi, bir to‘plam chipta va ledger hodisasi. Rasmiy callback javobi xavfsiz takrorlanadi. |
| Q06 | Brauzer qaytishi muvaffaqiyat ko‘rsatadi, backendda tasdiq hali yo‘q | Pending UI, QR yopiq. Ilova yopilib ochilganda ayni order tiklanadi. |
| Q07 | Taymer tugadi, PSP `PENDING/UNKNOWN` yoki tasdiq keyin keldi | Takroriy to‘lash amali chiqmaydi. Band terminal yoki kafolatli bekordan oldin bo‘shamaydi. Shartnoma doirasidagi tasdiq chiptani beradi. |
| Q08 | Band terminal tugagan, pul tashqarida tasdiqlangan | `PAYMENT_EXCEPTION`, ledger yozuvi va refund ishi yaratiladi. Boshqa xaridor joyi saqlanadi. |
| Q09 | Summa/merchant mos kelmaydi, provayder autentifikatsiyasi xato | Chipta va tasdiqlangan savdo yaratilmaydi. Hodisa auditi va kerakli eskalatsiya paydo bo‘ladi. |
| Q10 | Commitdan keyin worker o‘chadi, chek vaqtincha ishlamaydi | Ish qayta tiklanadi. Chipta `Chiptalarim`da ochiladi, chek holati ko‘rinadi, dublikat pul va QR chiqmaydi. |
| Q11 | Bir QR ikki kamera, keyin ayni skan ID qayta yuboriladi | Yangi ikkita so‘rovdan faqat biri kirishni tasdiqlaydi. Ayni skan ID avvalgi javobni qaytaradi. |
| Q12 | Noto‘g‘ri darvoza, bekor qilingan QR, kamera ruxsatsiz, internet uzilishi | Har holat matn bilan ajraladi. Qo‘lda kod tekshiriladi, oflayn skan kirishni tasdiqlamaydi. |
| Q13 | Refund tasdiqlanadi yoki rad etiladi, shu vaqtda skaner ishlaydi | Tasdiq ledger/QR holatini bir marta o‘zgartiradi. Muvaffaqiyatsiz refund hisobotga qaytarilgan pul sifatida kirmaydi. |
| Q14 | PSP 880 000 so‘m kutilgan, bankda 860 000 so‘m | Dashboard bankka 860 000 so‘m yozadi va 20 000 so‘m tafovutni ko‘rsatadi. Ayni fayl qayta import qilinsa yozuv ko‘paymaydi. |
| Q15 | Xaridor begona order ID ishlatadi, xodim ruxsatsiz refund yoki eksport qiladi | Ruxsat rad etiladi, ma’lumot ochilmaydi, tegishli hodisa auditlanadi. |
| Q16 | Android/iOS Telegram, target Desktop, 320–430 CSS px, och/qorong‘i mavzu | Checkout, qaytish, VoiceOver/TalkBack, klaviatura, safe-area va xarita/ro‘yxat ekvivalenti ishlaydi. |
| Q17 | Yuklama va zaxiradan tiklash | Tasdiqlangan SLO va RPO/RTO o‘lchanadi. Tiklashdan keyin inventar, audit, reyestrni PSP bilan solishtirish va jo‘natish tekshiriladi. |

## 13. Tashkilotchi tasdiqlaydigan qarorlar

| Qaror | Dastlabki taklif yoki kerakli ma’lumot | Egasi |
| --- | --- | --- |
| Savdo kanali va til | Telegram bot + Mini App, `uz-Latn`. Jamoa va stadion nomlari tashkilotchidan. | Mahsulot egasi |
| Birinchi stadion va uchrashuv | Tasdiqlangan sxema, sig‘im, sektor kodlari, raqamli yoki erkin joylashuv, darvozalar, brend elementlari. | Stadion va tashkilotchi |
| Narx va kvota | Haqiqiy Oddiy/CIP/VIP narxlari, imtiyozlar, xizmat haqi, rezerv va umumiy sig‘im. | Mahsulot egasi va moliya |
| Limit va muddat | Har xaridor/uchrashuvga 4 ta, checkout 10 daqiqa, faol PSP muddatlari shartnoma asosida. | Mahsulot egasi va PSP |
| Merchant va fiskal operatsiya | Payme yoki CLICK tanlovi, hisob raqami, settlement formati, chek va qaytarish hujjati, amaldagi maxfiylik/hosting talablari. | Moliya va yuridik egalar |
| Refund va tadbir o‘zgarishi | Muddat, xizmat haqi taqdiri, ishlatilgan chipta istisnosi, ko‘chirilgan tadbir, ommaviy refund va yordam kanali. | Tashkilotchi va moliya |
| Yuklama va stadion kirishi | Savdo cho‘qqisi, SLO, tarmoq rejasi, zaxira internet, skaner va nazoratchilar soni. | Texnik egasi va stadion |

## 14. Multi-agent bilan loyihani qurish

Ushbu TZ uchta agentning amaliy hissasi bilan tayyorlandi. Backend agent tranzaksion inventar, PSP muddatlari, moliya va QR invariantlarini ishlab chiqdi. Frontend agent Telegram lifecycle, API holatlari, qurilma va integratsiya sinovlarini belgiladi. UX/UI agenti Impeccable yordamida xarid, admin moliya va skaner oqimini shakllantirdi. Asosiy agent umumiy shartnoma, qabul mezonlari va rol konfiguratsiyalarini birlashtirdi.

| Codex agenti | Vazifa va topshiriladigan natija | Ishlatiladigan skill |
| --- | --- | --- |
| [`senior_backend`](../.codex/agents/senior_backend.toml) | PostgreSQL migratsiya va invariantlar, Telegram auth, OpenAPI, PSP adapter, ledger/reconciliation, refund, QR, integratsiya sinovlari | [`supabase-postgres-best-practices`](../.agents/skills/supabase-postgres-best-practices/SKILL.md), [`chiptabot-delivery`](../.agents/skills/chiptabot-delivery/SKILL.md) |
| [`senior_frontend`](../.codex/agents/senior_frontend.toml) | Mini App, admin va skaner implementatsiyasi, server holatlarini bog‘lash, qurilma/aloqa/PSP qaytish sinovlari | [`vercel-react-best-practices`](../.agents/skills/react-best-practices/SKILL.md), [`chiptabot-delivery`](../.agents/skills/chiptabot-delivery/SKILL.md) |
| [`senior_ux_ui`](../.codex/agents/senior_ux_ui.toml) | Impeccable `Operate` asosidagi UX, mobil va admin ekran holatlari, mikrocopy, sektor xaritasi muqobili, dizayn va accessibility ko‘rigi | `impeccable:impeccable`, [`web-design-guidelines`](../.agents/skills/web-design-guidelines/SKILL.md), [`chiptabot-delivery`](../.agents/skills/chiptabot-delivery/SKILL.md) |

**Ish ketma-ketligi.** Asosiy agent TZ va qabul mezonlarini ish partiyalariga ajratadi. Backend OpenAPI va test fixture tayyorlaydi, UX/UI ekranlar va xato matnlari xaritasini parallel ishlab chiqadi. Frontend mock bilan boshlaydi va OpenAPI tasdiqlangach real API’ga ulanadi. Backend va frontend bir-birining contract sinovlarini tekshiradi, UX/UI agent yakuniy real qurilma oqimini ko‘rib chiqadi. Asosiy agent barcha kritik Q01–Q17 natijasi va production kelishuvlarini tekshiradi.

Keyingi Codex sessiyasida ishni boshlash uchun prompt namunasi:

> `docs/futbol-chipta-boti-tz.md` bo‘yicha MVP’ni qur. `senior_backend`, `senior_frontend` va `senior_ux_ui` agentlarini ishga tushir. Ularning loyiha skilllarini yukla. Dastlab OpenAPI, buyurtma holatlari va UX oqimini kelishtir. So‘ng 3-bo‘limdagi bosqichlar bilan integratsiya va qabul sinovlarini bajar.

Codex rollari `.codex/agents`, loyiha skilllari `.agents/skills` katalogida. Impeccable ushbu ish muhitida o‘rnatilgan plugin. Boshqa jamoa muhitida loyiha rollarini yuklashda plugin ham mavjud bo‘lishi kerak. [Codex subagentlar](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Codex skilllari](https://learn.chatgpt.com/docs/build-skills)
