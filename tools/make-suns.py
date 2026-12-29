#!/usr/bin/env python3
"""Generates the article "The suns of Sunshine OS" (suns/index.html and uk/suns/index.html) in the look of the main pages: the same <style>,
header and footer are taken from index.html and uk/index.html (like tools/make-editions.py). The text is in this file (ARTICLE); a picture for
a sun is used when assets/suns/<id>.jpg exists. usage: python3 tools/make-suns.py"""
import re, pathlib, html
root = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root / "tools"))
from scale_css import scale_last_style

UI = {
 "en": {"lang": "en", "title": "The suns of Sunshine OS", "desc": "Sol, Sirius, Betelgeuse and its moons, Priorus, Midra and the other suns: the editions of Sunshine OS you choose on the star map.",
        "back": "Back to the main page", "all": "All editions and downloads", "home": "../", "assets": "../assets/", "editions": "../editions/", "switch": "../uk/suns/", "moons": "Moons", "cap_map": "On the star map", "cap_moons": "With two moons ticked: they start to orbit the sun", "cap_logo": "The logo", "cap_wall": "Wallpaper"},
 "uk": {"lang": "uk", "title": "Сонця Sunshine OS", "desc": "Sol, Sirius, Betelgeuse та її місяці, Priorus, Midra та інші сонця: збірки Sunshine OS, які ви обираєте на зоряній мапі.",
        "back": "На головну сторінку", "all": "Усі збірки та завантаження", "home": "../", "assets": "../../assets/", "editions": "../editions/", "switch": "../../suns/", "moons": "Місяці", "cap_map": "На зоряній мапі", "cap_moons": "З двома позначеними місяцями: вони починають обертатися навколо сонця", "cap_logo": "Логотип", "cap_wall": "Шпалери"},
}

ARTICLE = {
 "en": {
  "lead": "When you install Sunshine OS, the installer shows a sky. Every star on it is an edition, and the one you click becomes your Sun. A sun can have moons: small, optional sets of choices that orbit it. The Starmap includes Arch-based and NixOS Suns in one shared ISO, plus Priorus, Midra and Temple, which need a network to install. All eleven Suns are on the Starmap: Sol is stable, Sirius is alpha and the rest are beta. Each Sun has its own approach, logo and wallpapers.",
  "suns": [
   {"id": "sol", "name": "Sol", "tag": "The main edition",
    "body": ["Sol is the Sunshine OS most people should install. It is Arch Linux with KDE Plasma and the Hyprland desktop, the Sunshine tools, Btrfs snapshots with restore points, and the Sunshine Store. It is the edition that gets tested the most and the only one released on the Release channel today.",
             "Nothing in Sol is hidden behind a switch you have to find. It updates with one button, repairs itself with the doctor, and can be rolled back from the boot menu if an update goes wrong."]},
   {"id": "sirius", "name": "Sirius", "tag": "Declared, not assembled",
    "body": ["Sirius is Sol plus Nix. Core packages and services are written in one file, and the system is made to match it: <code>sunshine-declare plan</code> shows what would change, <code>apply</code> does it, and <code>rollback</code> returns to the previous file. Nix is a first-class package manager next to pacman, and an entry for NixOS appears automatically in the boot menu.",
             "Sirius is still being tested. It is the right choice if you like having your machine described in a file you can keep in git, and the wrong choice for a computer you cannot afford to break."]},
   {"id": "betelgeuse", "name": "Betelgeuse", "tag": "A SteamOS-style system in the Sunshine look",
    "body": ["Betelgeuse takes the idea of a console-like system, where the operating system stays out of your way and can always be put back, and dresses it in the Sunshine style. Its base protects <code>/usr</code> by keeping it read-only, takes snapshots so a bad update can be rolled back, offers a one-click factory reset, and adds the Steam Console session next to the desktop.",
             "On its own, that base is deliberately plain. What makes it yours are its moons. Tick any combination on the star map, next to the sun's description, and the installer adds exactly those. A moon only contains Sunshine-specific settings; the applications themselves come from their normal upstream packages."],
    "moons": [
     ("Luna", "Work and office. Printing and device discovery are switched on, and Word, Excel, PowerPoint and OpenDocument files open in LibreOffice."),
     ("Io", "Gaming. Kernel and system limits that games like, defaults for Gamemode and MangoHud, and a helper that prints good Steam launch options."),
     ("Titan", "Development. Bigger file-watcher limits, sensible shell and editor defaults, and optional git defaults you can turn on and off."),
     ("Europa", "Content creation. Real-time audio limits, a low-latency PipeWire setup, larger shader caches and a place for colour profiles."),
     ("Ganymede", "Study and education. A night-light schedule, a gentle break reminder that stays off until you switch it on, and an index of the documentation on your machine."),
     ("Triton", "Media centre. Access rules for HDMI-CEC and remote controls, a fullscreen Media Centre session and a power key that suspends."),
     ("Antares", "Homelab and cloud. Forwarding and container settings, Cockpit, and firewall profiles for Jellyfin, Nextcloud and WireGuard that describe ports without opening any.")],
    "after": "The moons are independent of each other. A gaming and study machine is Io and Ganymede; a workstation that also streams to the living room is Luna, Europa and Triton."}],
  "status_h": "Where things stand",
  "status": "Labels on the Starmap: Sol is stable; Betelgeuse, Capella, Polaris, Canopus, Eliz(Y3l4Z-4V3T4), Priorus and Midra are beta; Only Sirius is alpha. What was run: the text installer put Sol, Sirius, Betelgeuse, Capella, Polaris, Canopus and Eliz on virtual disks (301 cases, 2026-12-16 image, installed systems not booted); Betelgeuse with all seven moons was installed in a virtual machine (BIOS mode) and booted; a newer matrix that also boots the installed system had passed two of 222 cases when this was written (Sol with encryption on UEFI, Sirius on BIOS). Eirwen is beta on the Starmap and is not in either matrix. Priorus (Arch base, Gentoo Portage, online-only, purple and yellow) installs in a virtual machine and its Portage builds are not sandboxed. Midra (Gentoo Stage 3 with KDE Plasma, online-only) is beta: the installed system boots to the Plasma login in a virtual machine, and installing it from the ISO through Calamares and GRUB is still being verified. Temple (TempleOS converted in place) is a beta that runs in QEMU. Everything was tested in virtual machines, not on real hardware, and Secure Boot must be off. Treat every Sun except Sol as testing software. Sunshine OS is systemd-only: <a href=\"../systemd/\">why</a>. The wallpapers and logos of all the suns are in <a href=\"https://github.com/tak0dan/sunshineos-wallpapers\">their own repository</a>.",
 },
 "uk": {
  "lead": "Коли ви встановлюєте Sunshine OS, інсталятор показує небо. Кожна зірка на ньому — це збірка, а та, на яку ви клацнете, стає вашим Сонцем. У Сонця можуть бути місяці: невеликі необов'язкові набори налаштувань, що обертаються навколо нього. Усі одинадцять сонць є на мапі: Sol — stable, Sirius — alpha, решта — beta. Priorus, Midra і Temple потребують мережі для встановлення. У кожного свій логотип і шпалери.",
  "suns": [
   {"id": "sol", "name": "Sol", "tag": "Основна збірка",
    "body": ["Sol — це Sunshine OS, яку варто ставити більшості людей. Це Arch Linux з KDE Plasma та стільницею Hyprland, інструментами Sunshine, знімками Btrfs із точками відновлення та Sunshine Store. Це найпройденіша тестуванням збірка й наразі єдина, випущена в каналі Release.",
             "У Sol немає нічого, що ховалося б за перемикачем, який треба шукати. Вона оновлюється однією кнопкою, лагодить себе за допомогою doctor, а якщо оновлення пішло не так, її можна відкотити з меню завантаження."]},
   {"id": "sirius", "name": "Sirius", "tag": "Декларована, а не зібрана",
    "body": ["Sirius — це Sol плюс Nix. Основні пакунки й служби записуються в одному файлі, а система приводиться у відповідність до нього: <code>sunshine-declare plan</code> показує, що зміниться, <code>apply</code> застосовує, а <code>rollback</code> повертає попередній файл. Nix — повноцінний менеджер пакунків поряд із pacman, а пункт NixOS автоматично з'являється в меню завантаження.",
             "Sirius ще тестується. Вона підійде, якщо ви любите, щоб комп'ютер був описаний у файлі, який можна тримати в git, і не підійде для комп'ютера, який не можна ламати."]},
   {"id": "betelgeuse", "name": "Betelgeuse", "tag": "Система в стилі SteamOS у вигляді Sunshine",
    "body": ["Betelgeuse бере ідею системи на кшталт консолі, де операційна система не заважає і її завжди можна повернути, і вдягає її у стиль Sunshine. Її основа захищає <code>/usr</code>, залишаючи його лише для читання, робить знімки, щоб невдале оновлення можна було відкотити, пропонує скидання до заводських налаштувань одним кліком і додає сеанс Steam Console поряд зі стільницею.",
             "Сама по собі ця основа навмисно проста. Вашою її роблять місяці. Позначте будь-яку комбінацію на зоряній мапі, поруч з описом Сонця, і інсталятор додасть саме їх. Місяць містить лише налаштування, специфічні для Sunshine; самі програми беруться зі звичайних upstream-пакунків."],
    "moons": [
     ("Luna", "Робота й офіс. Увімкнено друк і виявлення пристроїв, а файли Word, Excel, PowerPoint та OpenDocument відкриваються в LibreOffice."),
     ("Io", "Ігри. Обмеження ядра й системи, які люблять ігри, типові налаштування Gamemode і MangoHud та помічник, що показує вдалі параметри запуску Steam."),
     ("Titan", "Розробка. Більші ліміти стеження за файлами, розумні типові налаштування оболонки й редактора та необов'язкові типові налаштування git, які можна вмикати й вимикати."),
     ("Europa", "Створення контенту. Ліміти для аудіо реального часу, PipeWire з малою затримкою, більші кеші шейдерів і місце для кольорових профілів."),
     ("Ganymede", "Навчання й освіта. Розклад нічного режиму, м'яке нагадування про перерви, яке вимкнене, доки ви його не ввімкнете, та індекс документації на вашому комп'ютері."),
     ("Triton", "Медіацентр. Правила доступу для HDMI-CEC і пультів, повноекранний сеанс Media Centre та кнопка живлення, що вмикає сон."),
     ("Antares", "Домашня лабораторія й хмара. Налаштування пересилання та контейнерів, Cockpit і профілі брандмауера для Jellyfin, Nextcloud та WireGuard, що описують порти, не відкриваючи жодного.")],
    "after": "Місяці не залежать один від одного. Комп'ютер для ігор і навчання — це Io та Ganymede; робоча станція, що ще й транслює у вітальню, — Luna, Europa та Triton."}],
  "status_h": "Як зараз справи",
  "status": "Позначки на зоряній мапі: Sol — stable; Betelgeuse, Capella, Polaris, Canopus, Eliz(Y3l4Z-4V3T4), Priorus і Midra — beta; лише Sirius — alpha. Що запускали: текстовий інсталятор поставив Sol, Sirius, Betelgeuse, Capella, Polaris, Canopus і Eliz на віртуальні диски (301 випадок, образ від 16.12.2026, встановлені системи не запускали); Betelgeuse з усіма сімома місяцями встановлено у віртуальній машині (режим BIOS) і завантажено; новіша матриця, що ще й завантажує встановлену систему, на момент написання пройшла два із 222 випадків (Sol із шифруванням на UEFI, Sirius на BIOS). Eirwen — beta на мапі, але її немає в жодній із матриць. Priorus (основа Arch, Gentoo Portage, лише онлайн, фіолетовий і жовтий) встановлюється у віртуальній машині, а збірки Portage працюють без пісочниці. Midra (Gentoo Stage 3 з KDE Plasma, лише онлайн) — beta: встановлена система завантажується до входу в Plasma у віртуальній машині, а встановлення з ISO через Calamares і GRUB ще перевіряється. Temple (TempleOS, перетворена на місці) — beta, що працює в QEMU. Усе перевірено у віртуальних машинах, а не на справжньому залізі, і Secure Boot має бути вимкнений. Усе, крім Sol, вважайте тестовим програмним забезпеченням. Sunshine OS працює лише на systemd: <a href=\"../systemd/\">чому</a>. Шпалери й логотипи всіх Сонць зібрані в <a href=\"https://github.com/tak0dan/sunshineos-wallpapers\">окремому репозиторії</a>.",
 },
}

EXTRA = {
 "en": [
  {"id": "capella", "name": "Capella", "tag": "A workshop for people who build things",
   "body": ["Capella is a strong developer setup that is ready after the first start. Editors, containers, language tooling and automation are installed together, so you do not spend the first evening assembling them.",
            "The editors and Git tools are Neovim, VSCodium, Helix, lazygit and the GitHub CLI. Containers come as Docker, Podman and Distrobox, with Kubernetes tools next to them. The Rust, Go, Node.js and Python toolchains come with uv and mise to manage versions. Compilers use build caches (ccache and sccache) and the fast mold linker, so rebuilding is quick. Automation is Ansible, OpenTofu, just and pre-commit.",
            "Capella is not released yet. The desktop applications it adds are Neovim, VSCodium, GitHub Desktop and Alacritty."]},
  {"id": "polaris", "name": "Polaris", "tag": "Privacy-hardened, with a pentest lab",
   "body": ["Polaris is a privacy-hardened XFCE desktop with security tools already installed, dressed in ASCII wallpapers. The firewall (nftables) blocks everything by default. Traffic can be sent through Tor, with bridge selection and a kill switch that cuts the network if Tor goes away.",
            "The tools are the usual ones for testing: Nmap, Wireshark, Metasploit and Ghidra, among others, and BlackArch can be set up from the Store. A lab mode opens the local network when you want to test on purpose, and closes it again when you are done; every change can be rolled back.",
            "Polaris also turns on AppArmor and the audit service and selects a post-quantum SSH profile, and four optional moons add tool sets: Web, Network, Forensics and OSINT. This part was tested with stand-ins (fake services), not on a running system yet. The Tor routing, the kill switch and the lab mode were tested in a container with real network behaviour. The bridges and the XFCE look are still untested, so treat Polaris as beta."]},
  {"id": "eirwen", "name": "Eirwen", "tag": "NixOS as the primary system",
   "body": ["Eirwen installs NixOS itself rather than Arch. Its configuration is a plain, readable <code>configuration.nix</code> edited in a graphical editor, and you apply it with <code>nixos-rebuild switch</code>. Flakes are not used. The live installer needs an internet connection to fetch NixOS, and the Starmap greys the star out while offline.",
            "Its look is blue-cyan with five wallpapers. The installer path and the configuration are written; the full Calamares install and the ISO tests are still pending, so treat Eirwen as beta: it is selectable on the Starmap, but it has not been installed end to end from the current ISO."]},
  {"id": "eliz", "name": "Eliz(Y3l4Z-4V3T4)", "tag": "The easiest, most welcoming everyday Sun",
   "body": ["Eliz is Arch with Plasma, built to be easy: guided health checks and repairs, recovery points around updates, rollback support, helpful maintenance tools and a broad selection of everyday software in a warm, polished desktop. Its palette is pink with a golden glow.",
            "The edition package and the five wallpapers are built. The installation tests from the ISO are still pending, so treat Eliz as beta."]},
  {"id": "priorus", "name": "Priorus", "tag": "Arch base, Gentoo Portage for your software",
   "body": ["Priorus sits on the Starmap between Sol and Midra. The base stays Arch: the kernel, boot loader, firmware, drivers and the desktop session are managed by pacman. The software you add is built and installed by Gentoo Portage, with a generated file map that keeps Portage from overwriting files that pacman owns. Like Midra, it uses a pacman-style command interpreter on top of Portage.",
            "Priorus is online-only: it needs a network connection in the live installer, and the Starmap greys the star out while offline. Its colours are purple with a yellow accent (provisional: the final values come from the Priorus star file).",
            "Priorus is new and has not been installed or tested end to end yet. Nothing here is a promise that it can be selected in the current ISO; the Starmap shows whether it can."]},
  {"id": "midra", "name": "Midra", "tag": "Gentoo Stage 3 with KDE Plasma (beta)",
   "body": ["Midra is a beta Sun. The installer pulls a Gentoo Stage 3 at installation time and build the system with KDE Plasma through Portage, with a command interpreter that accepts familiar pacman-style commands and translates them into Portage operations.", "Its visual identity uses a sulfur-yellow eclipse with a black core, turbulent flame ribbons and soot-dark shadows; the five wallpapers follow the shared SunshineOS scenes. Midra is online-only (it downloads Gentoo during the install). It is selectable on the Starmap. The installed system boots to the Plasma login in a virtual machine; installing it from the ISO through Calamares and GRUB is still being verified."]},
  {"id": "temple", "name": "Temple", "tag": "TempleOS, converted and extended (beta)",
   "body": ["Temple is TempleOS V5.03 converted in place, not imitated. A step-checked script adds donor code from Shrine and TinkerOS (public domain) and writes its own undo. The Temple desktop stays exactly as Terry A. Davis made it; Sunshine adds, only when you ask, a HolyC tiling window manager with a subset of Hyprland's config syntax, a paru-like package manager with hash-pinned repositories, and networking that is off until you switch it on.",
            "The installed system hosts the converted disk image in QEMU full-screen, so it starts on UEFI and BIOS machines alike. Temple needs an internet connection to install. TOOM is fetched from its author's repository only if you ask; it is not shipped. Light red on TempleOS blue, from the VGA palette.",
            "Tested in QEMU: conversion, networking, the package manager and the tiling layout. Not tested: the Calamares install path, real hardware, and parts of the window manager's key bindings. See the tests list in the SunshineOS repository."]},
  {"id": "ferruginea", "name": "Ferruginea", "tag": "Sol, rewritten in Rust (alpha)",
   "body": ["Ferruginea is an alpha Sun: everything in Sol on the same Arch base, with the Sunshine command-line tools coming from Rust. A package source of its own, sunshine-ferum, is searched before the main repository, so a Rust tool wins where one exists and the Sol tool stays where none does yet.",
            "One command, sunshine-rust-switch off, brings back the original tools. It needs an internet connection to install and is not tested on real hardware. Its artwork is red, rusted orange and gray."]},
  {"id": "sangvinius", "name": "Sangvinius", "tag": "Ferruginea, with Blood instead of Rust (alpha)",
   "body": ["Sangvinius is a child Sun of Ferruginea: it has everything Ferruginea has, and replaces a tool with its Blood version wherever one exists. Blood is a young language (0.0.26), so only four small tools are ported so far; the others stay Rust or Sol. Package sources in order: sunshine-sangvine, sunshine-ferum, sunshine.",
            "Root, boot and pacman-hook paths always use the original tools. It is an alpha, needs an internet connection and is not tested on real hardware. Its artwork is red, velvet and black."]},
  {"id": "canopus", "name": "Canopus", "tag": "For the people who build Sunshine OS",
   "body": ["Canopus is the image for the developers of Sunshine OS itself. One checkout builds the ISO, the Docker builder image, the WSL image and the store package; the command is <code>sunshine-hack</code>.",
            "Every part of the system is a component that can be swapped for another: a changed app catalogue, a new <code>sunshine-update</code>, other Calamares branding. The local choices live in one git-ignored file, and the tracked files are never edited. A virtual machine boots the unpacked filesystem directly (QEMU with virtiofs), so the loop is: edit, sync, boot in seconds, with no ISO to compress.",
            "It brings Docker, QEMU/KVM with OVMF, libvirt and Wine for test rigs, and the packaging and check tools: devtools, namcap, ShellCheck, shfmt, pytest, ruff and mypy. The VM tooling is built and tested with stubs; it has not yet been run against real QEMU."]},
 ],
 "uk": [
  {"id": "capella", "name": "Capella", "tag": "Майстерня для тих, хто будує",
   "body": ["Capella — це потужне середовище розробника, готове після першого запуску. Редактори, контейнери, інструменти мов і автоматизація встановлюються разом, тож перший вечір не йде на їх збирання.",
            "Редактори та інструменти Git: Neovim, VSCodium, Helix, lazygit і GitHub CLI. Контейнери — Docker, Podman і Distrobox, поруч — інструменти Kubernetes. Набори інструментів Rust, Go, Node.js і Python йдуть з uv та mise для керування версіями. Компілятори використовують кеші збірки (ccache і sccache) та швидкий компонувальник mold, тож перебудова швидка. Автоматизація — Ansible, OpenTofu, just і pre-commit.",
            "Capella ще не випущена. Графічні програми, які вона додає, — Neovim, VSCodium, GitHub Desktop і Alacritty."]},
  {"id": "polaris", "name": "Polaris", "tag": "З посиленою приватністю та лабораторією для тестів",
   "body": ["Polaris — це XFCE з посиленою приватністю та вже встановленими інструментами безпеки, у ASCII-шпалерах. Брандмауер (nftables) за замовчуванням блокує все. Трафік можна пустити через Tor, з вибором мостів і вимикачем, що відрізає мережу, якщо Tor зникає.",
            "Інструменти — звичні для тестування: Nmap, Wireshark, Metasploit, Ghidra та інші, а BlackArch можна налаштувати зі Store. Режим лабораторії відкриває локальну мережу, коли ви тестуєте навмисно, і закриває її після; кожну зміну можна відкотити.",
            "Polaris також вмикає AppArmor і службу аудиту та обирає постквантовий профіль SSH, а чотири необов’язкові місяці додають набори інструментів: Web, Network, Forensics і OSINT. Це перевірено на заглушках (підроблені служби), а не на працюючій системі. Маршрутизацію через Tor, вимикач і режим лабораторії перевірено в контейнері зі справжньою мережею. Мости та вигляд XFCE ще не перевірені, тож вважайте Polaris бета-версією."]},
  {"id": "eirwen", "name": "Eirwen", "tag": "NixOS як основна система",
   "body": ["Eirwen встановлює саме NixOS, а не Arch. Її конфігурація — звичайний зрозумілий <code>configuration.nix</code>, який редагується в графічному редакторі й застосовується через <code>nixos-rebuild switch</code>. Flakes не використовуються. Для NixOS живий інсталятор потребує інтернету, а без нього зоря на мапі стає сірою.",
            "Її вигляд — синьо-блакитний, п'ять шпалер. Шлях встановлення й конфігурація написані; повне встановлення через Calamares і тести ISO ще попереду, тож вважайте Eirwen бета-версією: її можна обрати на мапі, але від початку до кінця з поточного ISO вона ще не встановлювалася."]},
  {"id": "eliz", "name": "Eliz(Y3l4Z-4V3T4)", "tag": "Найпростіше й найдружніше сонце для щоденного використання",
   "body": ["Eliz — це Arch із Plasma, створений бути простим: зрозумілі перевірки стану й ремонт, точки відновлення навколо оновлень, відкат, корисні інструменти обслуговування та широкий набір повсякденних програм у теплому охайному середовищі. Палітра рожева із золотим сяйвом.",
            "Пакунок збірки й п'ять шпалер готові. Тести встановлення з ISO ще попереду, тож вважайте Eliz бета-версією."]},
  {"id": "priorus", "name": "Priorus", "tag": "Основа Arch, Gentoo Portage для вашого ПЗ",
   "body": ["Priorus стоїть на зоряній мапі між Sol і Midra. Основа лишається Arch: ядро, завантажувач, мікропрограми, драйвери й сеанс стільниці керуються pacman. Програми, які ви додаєте, збирає й встановлює Gentoo Portage, а згенерована мапа файлів не дає Portage перезаписати файли, що належать pacman. Як і в Midra, зверху Portage працює інтерпретатор команд у стилі pacman.",
            "Priorus працює лише онлайн: у живому інсталяторі потрібне мережеве з'єднання, а без нього зоря на мапі стає сірою. Кольори — фіолетовий із жовтим акцентом (тимчасово: остаточні значення беруться з файлу зорі Priorus).",
            "Priorus новий і ще не встановлювався та не тестувався від початку до кінця. Це не обіцянка, що його можна вибрати в поточному ISO; це покаже зоряна мапа."]},
  {"id": "midra", "name": "Midra", "tag": "Gentoo Stage 3 з KDE Plasma (beta)",
   "body": ["Midra — beta-сонце. Інсталятор під час встановлення завантажує Gentoo Stage 3 і зібрати систему з KDE Plasma через Portage, з інтерпретатором команд, що приймає звичний синтаксис pacman і перетворює його на операції Portage.", "Візуальний образ — сірчано-жовте затемнення з чорним ядром, мінливі язики полум'я й темні тіні; п'ять шпалер відтворюють спільні сцени SunshineOS. Midra працює лише онлайн (Gentoo завантажується під час встановлення). Її можна обрати на мапі. Встановлена система завантажується до входу в Plasma у віртуальній машині; встановлення з ISO через Calamares і GRUB ще перевіряється."]},
  {"id": "temple", "name": "Temple", "tag": "TempleOS, перетворена й розширена (бета)",
   "body": ["Temple — це TempleOS V5.03, перетворена на місці, а не наслідувана. Скрипт із покроковою перевіркою додає код Shrine і TinkerOS (суспільне надбання) і пише власний скасувальний скрипт. Стільниця Temple лишається такою, якою її зробив Террі А. Девіс; Sunshine додає лише на ваш запит тайловий віконний менеджер на HolyC із підмножиною синтаксису конфігурації Hyprland, менеджер пакунків у дусі paru з прив'язаними хешами та мережу, яка вимкнена, доки ви її не ввімкнете.",
            "Встановлена система запускає перетворений образ диска в QEMU на весь екран, тож працює і на UEFI, і на BIOS. Для встановлення Temple потрібен інтернет. TOOM завантажується з репозиторію автора лише на ваш запит і не постачається. Світло-червоний на синьому TempleOS, з палітри VGA.",
            "Перевірено в QEMU: перетворення, мережа, менеджер пакунків і тайловий розклад. Не перевірено: шлях встановлення через Calamares, справжнє залізо і частину гарячих клавіш віконного менеджера."]},
  {"id": "ferruginea", "name": "Ferruginea", "tag": "Sol, переписана на Rust (alpha)",
   "body": ["Ferruginea — alpha-сонце: усе, що є в Sol, на тій самій основі Arch, але консольні інструменти Sunshine походять із Rust. Власне джерело пакунків sunshine-ferum шукається раніше за головний репозиторій, тож інструмент на Rust перемагає там, де він є, а інструмент Sol лишається там, де його ще немає.",
            "Одна команда, sunshine-rust-switch off, повертає початкові інструменти. Для встановлення потрібен інтернет; на справжньому залізі не перевірялася. Графіка червона, іржаво-помаранчева й сіра."]},
  {"id": "sangvinius", "name": "Sangvinius", "tag": "Ferruginea, але з Blood замість Rust (alpha)",
   "body": ["Sangvinius — дочірнє сонце Ferruginea: має все, що має Ferruginea, і замінює інструмент його версією на Blood, де вона є. Blood — молода мова (0.0.26), тож поки портовано лише чотири малі інструменти; решта лишається на Rust або Sol. Порядок джерел пакунків: sunshine-sangvine, sunshine-ferum, sunshine.",
            "Шляхи root, завантаження та pacman-хуків завжди використовують оригінальні інструменти. Це alpha, потрібен інтернет, на справжньому залізі не перевірялася. Графіка червона, оксамитова й чорна."]},
  {"id": "canopus", "name": "Canopus", "tag": "Для тих, хто будує Sunshine OS",
   "body": ["Canopus — образ для розробників самої Sunshine OS. З одного репозиторію збираються ISO, образ Docker-збирача, образ WSL і пакунок Store; команда — <code>sunshine-hack</code>.",
            "Кожна частина системи — компонент, який можна замінити іншим: змінений каталог програм, новий <code>sunshine-update</code>, інше оформлення Calamares. Локальний вибір живе в одному файлі поза git, а відстежувані файли ніколи не змінюються. Віртуальна машина завантажує розпаковану файлову систему напряму (QEMU з virtiofs), тож цикл такий: змінив, синхронізував, завантажив за секунди, без стискання ISO.",
            "Є Docker, QEMU/KVM з OVMF, libvirt і Wine для тестових стендів та інструменти пакування й перевірок: devtools, namcap, ShellCheck, shfmt, pytest, ruff і mypy. Інструменти ВМ написані й перевірені із заглушками; на справжньому QEMU їх ще не запускали."]},
 ],
}

def dimattr(name):
    try:
        from PIL import Image
        w, h = Image.open(root / "assets" / "suns" / name).size
        return ' width="%d" height="%d"' % (w, h)
    except Exception:
        return ""

def build(code):
    t, a = UI[code], dict(ARTICLE[code]); a["suns"] = a["suns"] + EXTRA[code]
    src = (root / ("index.html" if code == "en" else "uk/index.html")).read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", src, re.S).group(0)
    header = re.search(r"<header class=\"nav\".*?</header>", src, re.S).group(0)
    footer = re.search(r"<footer>.*?</footer>", src, re.S).group(0)
    fonts = re.search(r"<link rel=\"preload\" href=\"(?:\.\./)?assets/fonts/geist-latin.woff2\".*?fonts.css\">", src, re.S).group(0)
    fonts = re.sub(r'(href)="(?:\.\./)?assets/', lambda m: '%s="%s' % (m.group(1), t["assets"]), fonts)
    themescript = re.search(r"<script>\ntry\{var t=localStorage.*?</script>", src, re.S).group(0)
    def fix(h):
        h = re.sub(r'(href|src)="(?:\.\./)?assets/', lambda m: '%s="%s' % (m.group(1), t["assets"]), h)
        h = h.replace('href="suns/"', 'href="./"').replace('href="#', 'href="../#')
        h = h.replace('class="nav" id="nav"', 'class="nav solid" id="nav"')
        h = h.replace('href="uk/" hreflang="uk"', 'href="%s" hreflang="uk"' % t["switch"]) if code == "en" else h.replace('href="../" hreflang="en"', 'href="%s" hreflang="en"' % t["switch"])
        return h
    header, footer = fix(header), fix(footer)
    footer = re.sub(r"<canvas id=\"fpx\"[^>]*></canvas>", "", footer)
    sections = []
    for s in a["suns"]:
        figs = []
        for suffix, cap in (("-map", t["cap_map"]), ("-moons", t["cap_moons"]), ("-logo", t["cap_logo"]), ("", t["cap_wall"])):
            ext = "png" if suffix == "-logo" else "jpg"
            if (root / "assets" / "suns" / (s["id"] + suffix + "." + ext)).exists():
                figs.append('<figure class="sf %s"><img src="%ssuns/%s%s.%s" alt="%s: %s" loading="lazy" decoding="async"%s><figcaption>%s</figcaption></figure>' % (suffix[1:] or "wall", t["assets"], s["id"], suffix, ext, html.escape(s["name"]), cap, dimattr(s["id"] + suffix + "." + ext), cap))
        fig = '<div class="sunfigs">%s</div>' % "".join(figs) if figs else ""
        body = "".join("<p>%s</p>" % p for p in s["body"])
        moons = ""
        if s.get("moons"):
            moons = '<h3>%s</h3><ul class="moonlist">%s</ul><p>%s</p>' % (t["moons"], "".join("<li><b>%s</b> %s</li>" % (html.escape(n), html.escape(d)) for n, d in s["moons"]), s["after"])
        sections.append('<section class="sun" id="%s"><h2>%s <span class="tg">%s</span></h2>%s%s%s</section>' % (s["id"], html.escape(s["name"]), html.escape(s["tag"]), fig, body, moons))
    page = '''<!doctype html>
<html lang="LANG" data-theme="sunrise">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>TITLE · Sunshine OS</title>
<meta name="description" content="DESC">
<meta property="og:site_name" content="Sunshine OS">
<meta property="og:title" content="TITLE · Sunshine OS">
<meta name="theme-color" content="#0e0a1a">
<link rel="icon" type="image/png" href="ASSETSfavicon.png">
FONTS
THEMESCRIPT
STYLE
<style>
.art{max-width:46rem}
.art .lead{margin-top:16px;color:var(--text);font-size:18px;line-height:1.7}
.sun{border-top:1px solid var(--border-subtle);padding:40px 0;margin-top:32px}
.sun h2{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;font-size:30px;font-weight:600;letter-spacing:-.02em}
.sun h2 .tg{font-size:15px;font-weight:400;color:var(--text-secondary)}
.sun h3{margin-top:28px;font-size:18px;font-weight:600}
.sun p{margin-top:14px;color:var(--text-secondary);font-size:16px;line-height:1.75}
.sun code{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:14px}
.sunfigs{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin:20px 0 0}.sf{margin:0}.sf img{width:100%;height:auto;display:block;border:1px solid var(--border-subtle)}.sf.map,.sf.moons{grid-column:1/-1}.sf.logo img{border:0;background:#1c1824;padding:12px;max-width:200px}.sf figcaption{margin-top:6px;font-size:13px;color:var(--text-secondary)}@media(max-width:640px){.sunfigs{grid-template-columns:1fr}}
.moonlist{margin:12px 0 0;padding-left:20px;color:var(--text-secondary);font-size:15px;line-height:1.75}
.moonlist li+li{margin-top:8px}.moonlist b{color:var(--text)}
.status{border-top:1px solid var(--border-subtle);padding:32px 0}
.status h2{font-size:22px;font-weight:600}.status p{margin-top:12px;color:var(--text-secondary);line-height:1.75}
.back{display:inline-flex;align-items:center;min-height:44px;margin-bottom:16px;color:var(--text-secondary);font-size:14px}
@media(min-width:1024px){
.art{max-width:none}
.art .lead{max-width:70rem;font-size:clamp(18px,1.3vw,28px)}
.sun{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);column-gap:clamp(32px,5vw,140px);align-items:start}
.sun>h2{grid-column:1/-1}
.sun>.sunfigs{grid-column:1;grid-row:2/span 40;margin-top:8px}
.sun>:not(h2):not(.sunfigs){grid-column:2}
.sun p,.moonlist{font-size:clamp(16px,1.05vw,24px)}
.status{max-width:70rem}
}
</style>
</head>
<body>
HEADER
<main id="main">
<div class="inner art">
  <a class="back" href="HOME#install">&larr; BACK</a>
  <h1 class="h" style="font-size:36px;font-weight:600;letter-spacing:-.03em">TITLE</h1>
  <p class="lead">LEAD</p>
  SECTIONS
  <div class="status"><h2>STATUSH</h2><p>STATUS</p><p><a class="btn secondary" href="EDITIONS">ALL</a></p></div>
</div>
</main>
FOOTER
</body>
</html>
'''
    for k, v in {"LANG": t["lang"] if False else ("en" if code == "en" else "uk"), "TITLE": html.escape(t["title"]), "DESC": html.escape(t["desc"]), "ASSETS": t["assets"],
                 "FONTS": fonts, "THEMESCRIPT": themescript, "STYLE": style, "HEADER": header, "FOOTER": footer, "HOME": t["home"], "BACK": t["back"],
                 "LEAD": a["lead"], "SECTIONS": "\n  ".join(sections), "STATUSH": a["status_h"], "STATUS": a["status"], "EDITIONS": t["editions"], "ALL": t["all"]}.items():
        page = page.replace(k, v)
    out = root / ("suns" if code == "en" else "uk/suns")
    out.mkdir(parents=True, exist_ok=True)
    page = scale_last_style(page)
    (out / "index.html").write_text(page, encoding="utf-8")
    print("wrote", out / "index.html", len(page), "bytes")

for c in ("en", "uk"):
    build(c)
