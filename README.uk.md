🌐 **[tak0dan.github.io/sunshineos-site/uk](https://tak0dan.github.io/sunshineos-site/uk/)** &nbsp;·&nbsp; [English](README.md) &nbsp;·&nbsp; Українська

<div align="center">

<img src="assets/readme/logo.png" width="112" alt="Логотип Sunshine OS">

# Sunshine OS — вебсайт

**Красиве середовище. Система, створена для роботи.**

<a href="https://tak0dan.github.io/sunshineos-site/uk/?download=1#install"><img src="assets/readme/btn-download-uk.svg" alt="Завантажити Sunshine OS" height="56"></a>&nbsp;&nbsp;<a href="https://tak0dan.github.io/sunshineos-site/uk/"><img src="assets/readme/btn-site-uk.svg" alt="Відкрити сайт" height="56"></a>

<img src="assets/readme/palette.svg" width="720" alt="">

</div>

![Головна сторінка Sunshine OS](assets/screenshots/hero.png)

## Красиве середовище. Система, створена для роботи.

Sunshine OS поєднує свободу й свіжість Arch Linux із зручністю ретельно налаштованого середовища. Найновіші пакети, єдиний магазин програм, інтуїтивне середовище Hyprland і повний набір засобів для обслуговування та відновлення системи.

**Красива назовні. Продумана всередині.**

![Вступ](assets/screenshots/intro.png)

## Встановлення

Жовта кнопка Cloudflare — основний спосіб завантаження. Поруч показуються доступні профілі стиснення ISO. Додатковий рушій JavaScript у сторінці послідовно отримує частини з GitHub і збирає ISO у вибраному файлі браузера. Деякі браузери або мережі блокують запити GitHub з іншого джерела; сторінка повідомить про це й запропонує скрипти для Linux і Windows як третій спосіб. Сторінка бере версію, розмір і SHA-256 з `release.json`.

Рушій працює у браузері на статичній сторінці GitHub Pages і не потребує сервера чи проксі. Потрібен Chromium із потоковим збереженням файлів; якщо GitHub блокує запити, скористайтеся скриптами нижче.

![Розділ встановлення](assets/screenshots/install.png)

## Що входить

Два графічні середовища (KDE Plasma і Hyprland), знімки Btrfs, Sunshine Store, кольори зі шпалер, відновлення завантаження та менеджера пакетів, шифрування диска та інше.

![Можливості](assets/screenshots/features.png)

## Системні інструменти

Команди для перевірки та відновлення системи: `sunshine-doctor`, `sunshine-snapshot`, `sunshine-identity`, `sunshine-boot-repair`, `sunshine-fix-pacman`, `sunshine-cleanup`, `sunshine-update`.

![Системні інструменти](assets/screenshots/tools.png)

## Складові системи

![Складові системи](assets/screenshots/specs.png)

## Теми

Сторінка бере кольори з тієї самої палітри, що й середовище. Натискайте `T`, щоб перемикати Світанок, Полудень, Жар, Присмерк і Північ.

![Теми](assets/screenshots/themes.png)

## Мови

Сайт існує англійською (`index.html`, джерело), українською (`uk/`), іспанською (`es/`) та французькою (`fr/`), з перемикачем EN / UA / ES / FR у навігації. Перекладені сторінки генеруються, а не редагуються вручну. Мови — це дані: один каталог рядків на мову, `tools/i18n/<мова>.json`, з тими самими ідентифікаторами, що й `tools/i18n/en.json`.

```sh
python3 tools/build-all.py   # перевіряє каталоги й збирає сторінки для всіх мов
python3 tools/check-links.py
```

Змініть `index.html`, додайте англійський текст нового фрагмента в `en.json` під новим ідентифікатором `home.NNN`, а переклад — у кожен інший каталог (`tools/check-i18n.py` покаже, чого бракує), запустіть збірку й закомітьте сторінки.

## Посилання для завантаження

`https://tak0dan.github.io/sunshineos-site/?download=1#install` відкриває сторінку й починає завантаження ISO з неї, тож відвідувач залишається на сайті. Це посилання використовує кнопка «Завантажити» в README репозиторію Sunshine OS. Для української сторінки додайте `uk/` перед `?`.

## Структура репозиторію

| Шлях | Призначення |
| --- | --- |
| `index.html` | Англійська сторінка: розмітка, стилі та скрипти |
| `uk/`, `es/`, `fr/` | Перекладені сторінки, згенеровані `tools/build-all.py` |
| `release.json` | Опубліковані випуски; кнопка (версія, архітектура, розмір), команда для флешки та список випусків генеруються з нього |
| `assets/` | Спрайти піксельного логотипа, шпалери, знімки екрана та зображення для README |
| `tools/i18n/` | Каталог рядків для кожної мови (`en.json` — джерело) |

## Випуск

`tools/release-github.sh` у [репозиторії Sunshine OS](https://github.com/tak0dan/SunshineOS) завантажує ISO та додає запис у `release.json`. Надішліть цей файл — і сторінка покаже нову версію та її профілі стиснення без змін в `index.html`.

## Запуск локально

```sh
python3 -m http.server 8000
# відкрийте http://localhost:8000
```

---

## Stay with Ukraine — залишайтеся з Україною

[![#StayWithUkraine](https://img.shields.io/badge/%F0%9F%87%BA%F0%9F%87%A6-%23StayWithUkraine-0057b7?style=for-the-badge&labelColor=ffd700)](https://unitedhelpukraine.org/how-you-can-help/)

<img src="assets/readme/ukraine-uk.svg" alt="Країну творця, Україну, росія вторглася в 2014 році, а в 2022 — повномасштабно. Війна триває. #russiaIsATerroristState" width="100%">

[Буча](https://uk.wikipedia.org/wiki/Бучанська_різанина) · [Ірпінь](https://uk.wikipedia.org/wiki/Битва_за_Ірпінь) · [Крим](https://uk.wikipedia.org/wiki/Анексія_Криму_(2014)) · [Донецьк і Луганськ](https://uk.wikipedia.org/wiki/Війна_на_сході_України) · [Кримські татари](https://uk.wikipedia.org/wiki/Депортація_кримських_татар) · [Викрадені діти](https://uk.wikipedia.org/wiki/Викрадення_дітей_під_час_російського_вторгнення_в_Україну) · [Воєнні злочини](https://uk.wikipedia.org/wiki/Воєнні_злочини_Росії) · [Повномасштабне вторгнення](https://uk.wikipedia.org/wiki/Російське_вторгнення_в_Україну_(з_2022))

<p align="center"><b>#StayWithUkraine</b> &nbsp;·&nbsp; <b>#russiaIsATerroristState</b></p>

## Сонця й місяці

Спільний ISO використовує зоряну мапу для вибору Сонця та, де є, місяців. На мапі представлені одинадцять Сонць: Sol, Sirius, Betelgeuse, Capella, Polaris, Canopus, Eirwen, Eliz, Priorus, Midra і Temple. Їхні позначки на мапі: stable (Sol), alpha (Sirius) і beta (усі інші); для встановлення Eirwen, Priorus, Midra і Temple потрібна мережа. Тести за цими позначками запускали лише у віртуальних машинах. Сторінка `systemd/` (її створює `tools/make-systemd.py`, англійською й українською) пояснює, чому Sunshine OS працює лише на systemd. Опис і готовність дивіться на [сторінці сонць](uk/suns/).
