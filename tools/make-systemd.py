#!/usr/bin/env python3
"""Writes systemd/index.html and uk/systemd/index.html: the page that explains why Sunshine OS is systemd-only.
It reuses the frame (head, styles, header, footer) of the generated suns pages, so run tools/make-suns.py first.
The text is the website version of docs/SYSTEMD-ONLY.md in the SunshineOS repository; keep the two in step."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = {
    "en": dict(src="suns/index.html", out="systemd/index.html", title="Why Sunshine OS is systemd-only", back="Back to the main page", html="""
  <p class="lead">Sunshine OS runs systemd and offers no OpenRC, runit, s6 or dinit. This page says why, what that costs and where to go if you need another init. It is a decision about what we can keep working, not a statement about which init is better.</p>
  <section class="status"><h2>The short version</h2><p>Artix Linux does the multi-init job properly: its own repositories, init packages and ISOs for four inits. Doing it half-way would be worse than not doing it, so Sunshine does not try. Our job is a safe, repairable Arch system with one init that we test completely. If you want a non-systemd Arch, use <a href="https://artixlinux.org/">Artix</a>.</p></section>
  <section class="status"><h2>What would break</h2><p>Counted in the Sunshine OS repository on 2026-12-23:</p><ul>
    <li><b>Tools and installer.</b> 68 files call <code>systemctl</code> and 10 call <code>journalctl</code> (doctor, diagnose, the support report).</li>
    <li><b>Background jobs.</b> 58 service units, 13 timers, 4 path units and 4 sockets: the update notifier, the health and diagnose timers, snapshot hooks, <code>fstrim</code>, <code>paccache</code>, <code>reflector</code>, the Polaris firewall and hardening.</li>
    <li><b>Recovery.</b> The self-repair watchdog is a systemd setting next to <code>panic=30</code>; the boot guard, <code>sunshine-rescue</code> and the snapshot boot entries are driven by units and <code>systemctl</code> calls.</li>
    <li><b>Desktop.</b> SDDM runs as a systemd service, and the Plasma, GNOME and Hyprland sessions use <code>logind</code> for seats, sessions and power.</li>
    <li><b>The other Suns.</b> Sirius, Eirwen (NixOS) and Midra (Gentoo stage 3 with the systemd profile) are all systemd systems.</li></ul>
    <p>Each of these would need a second implementation and a second test matrix. The install matrix (301 cases for the Arch Suns) and the break tests run one init; doubling them is not possible in the time we have, and an untested init is a promise we cannot keep.</p></section>
  <section class="status"><h2>What this means for you</h2><ul>
    <li>Sunshine OS packages may use systemd units, <code>tmpfiles.d</code>, <code>sysusers.d</code> and <code>systemctl</code> without a fallback.</li>
    <li>Patches that add another init to the installer are only accepted with their own tested matrix and an owner.</li>
    <li>There is no systemd-free flavor and no <code>elogind</code> swap.</li></ul></section>
  <section class="status"><h2>If you still want another init</h2><ul>
    <li><a href="https://artixlinux.org/">Artix Linux</a> (OpenRC, runit, s6, dinit) for the Arch way.</li>
    <li><a href="https://voidlinux.org/">Void Linux</a> (runit) for a different base.</li>
    <li>Gentoo with OpenRC (Midra uses the systemd stage 3 and is not an OpenRC system).</li></ul></section>
  <section class="status"><h2>When we would revisit this</h2><p>If someone owns an init flavor end to end: its own package set, its own update path, its own entries in the install matrix and a break-test report, while the Arch Suns stay green. Until then the answer is no, and it is the honest one.</p></section>
"""),
    "uk": dict(src="uk/suns/index.html", out="uk/systemd/index.html", title="Чому Sunshine OS працює лише на systemd", back="Назад на головну", html="""
  <p class="lead">Sunshine OS працює на systemd і не пропонує OpenRC, runit, s6 чи dinit. Тут пояснено чому, чого це коштує й куди йти, якщо потрібна інша система ініціалізації. Це рішення про те, що ми здатні підтримувати робочим, а не твердження про те, яка init краща.</p>
  <section class="status"><h2>Коротко</h2><p>Artix Linux робить роботу з кількома init як слід: власні репозиторії, пакунки init і ISO для чотирьох систем. Зробити це наполовину гірше, ніж не робити, тому Sunshine не береться. Наше завдання — безпечна система Arch, яку можна полагодити, з однією init, яку ми перевіряємо повністю. Якщо потрібен Arch без systemd, скористайтеся <a href="https://artixlinux.org/">Artix</a>.</p></section>
  <section class="status"><h2>Що б зламалося</h2><p>Підраховано в репозиторії Sunshine OS 23.12.2026:</p><ul>
    <li><b>Інструменти й інсталятор.</b> 68 файлів викликають <code>systemctl</code>, 10 — <code>journalctl</code> (doctor, diagnose, звіт для підтримки).</li>
    <li><b>Фонові завдання.</b> 58 службових юнітів, 13 таймерів, 4 юніти path і 4 сокети: сповіщення про оновлення, таймери health і diagnose, гачки знімків, <code>fstrim</code>, <code>paccache</code>, <code>reflector</code>, брандмауер і захист Polaris.</li>
    <li><b>Відновлення.</b> Сторожовий таймер самовідновлення — налаштування systemd поруч із <code>panic=30</code>; boot guard, <code>sunshine-rescue</code> і пункти завантаження зі знімками працюють через юніти та виклики <code>systemctl</code>.</li>
    <li><b>Стільниця.</b> SDDM працює як служба systemd, а сеанси Plasma, GNOME і Hyprland користуються <code>logind</code> для місць, сеансів і живлення.</li>
    <li><b>Інші Сонця.</b> Sirius, Eirwen (NixOS) і Midra (Gentoo stage 3 із профілем systemd) — усі системи на systemd.</li></ul>
    <p>Кожне з цього потребувало б другої реалізації та другої матриці тестів. Матриця встановлення (301 випадок для Сонць на Arch) і тести на злам працюють з однією init; подвоїти їх за наявний час неможливо, а неперевірена init — обіцянка, яку ми не можемо виконати.</p></section>
  <section class="status"><h2>Що це означає для вас</h2><ul>
    <li>Пакунки Sunshine OS можуть користуватися юнітами systemd, <code>tmpfiles.d</code>, <code>sysusers.d</code> і <code>systemctl</code> без запасного шляху.</li>
    <li>Латки, що додають іншу init до інсталятора, приймаються лише з власною перевіреною матрицею та відповідальною людиною.</li>
    <li>Немає збірки без systemd і заміни на <code>elogind</code>.</li></ul></section>
  <section class="status"><h2>Якщо інша init усе ж потрібна</h2><ul>
    <li><a href="https://artixlinux.org/">Artix Linux</a> (OpenRC, runit, s6, dinit) — шлях Arch.</li>
    <li><a href="https://voidlinux.org/">Void Linux</a> (runit) — інша основа.</li>
    <li>Gentoo з OpenRC (Midra використовує stage 3 із systemd і не є системою OpenRC).</li></ul></section>
  <section class="status"><h2>Коли ми повернемося до цього</h2><p>Якщо хтось візьме на себе збірку з іншою init від початку до кінця: власний набір пакунків, власний шлях оновлення, власні рядки в матриці встановлення й звіт про злам — а Сонця на Arch лишатимуться зеленими. До того відповідь — ні, і вона чесна.</p></section>
"""),
}

for lang, c in PAGES.items():
    src = open(os.path.join(ROOT, c["src"]), encoding="utf-8").read()
    head, rest = src.split('<main id="main">', 1)
    tail = rest.split("</main>", 1)[1]
    back = re.search(r'<a class="back" href="[^"]*">', rest).group(0)
    head = re.sub(r"<title>.*?</title>", "<title>%s · Sunshine OS</title>" % c["title"], head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*"', r'\1%s · Sunshine OS"' % c["title"], head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*"', r'\1%s"' % c["title"], head, count=1)
    page = "%s<main id=\"main\">\n<div class=\"inner art\">\n  %s&larr; %s</a>\n  <h1 class=\"h\" style=\"font-size:36px;font-weight:600;letter-spacing:-.03em\">%s</h1>%s</div>\n</main>%s" % (head, back, c["back"], c["title"], c["html"], tail)
    out = os.path.join(ROOT, c["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    print("wrote", out, len(page), "bytes")
