#!/usr/bin/env python3
"""HTML-проверки лендинга skipi.app (stdlib-only, без сети).

Волна «redesign v2 — journey» (owner, 05.08). Вердикт владельца по v1:
«слишком много всего», «пользователь должен путешествовать по сайту,
а не читать». Новая структура: сайт = путешествие из сцен.

Сайт англоязычный (owner 03.09: «это убери с сайта совсем. пока только
английский язык»). Переключателя языков нет; прежние языковые адреса
(/ru/, /tl/, /hi/, /id/ и их /story/) живут как заглушки-редиректы на
английскую версию — ссылки из внешнего мира не ломаются.

Второе owner-решение 03.09 — «английский на главный адрес»: английский
контент /en/for-companies/ и /en/presentation/ переехал на /for-companies/
и /presentation/ (русские версии этих двух страниц заменены английскими,
текст остался в истории git), а /en/-двойники стали заглушками-переходами
на верхний уровень. Зеркало /en/ и /en/story/ (canonical на корень)
сохраняется как было.

Скелет (FigJam-борд владельца):
  1. Вход (index): root/en — развилка трёх ролей ПРЯМО в hero (№135,
     owner 14.08): моряк → assistant, крюинг → /app/crewing,
     брокер → /app/broker; «What is Skipi» → /story/.
  2. Путешествие /story/ — полноэкранные главы:
     prologue → assistant (identity-канон) → apps → contours → start
  3. Все пути сходятся в assistant.skipi.app.

Группы проверок:
  A — вход: два действия, лёгкость (бюджет слов).
  S — story: сцены-главы, identity-канон, apps, contours, финальный CTA.
  I — инварианты: все .cta → assistant, светлая тема, никаких новых
      внешних CDN, downloads не сломан, sitemap.
  R — прежние языковые адреса редиректят на английский.
  X — англоязычность: переключателя нет, неанглийских hreflang нет,
      русских страниц не осталось.
  DL — страница загрузок и её заглушка англоязычные.
  PR — строка присутствия на входных страницах (owner 10.09): «нужно
      показать, что у приложения есть линкедин страница, и есть аппстор
      приложение и гугл андройд плей маркет аккаунт». Ровно места, где
      Skipi есть, без обёртки из слов; RU и EN одинаково.
  DA — страница удаления аккаунта /delete-account/ (07.09, требование
      Google Play и Apple 5.1.1(v)): путь в приложении, письмо, честный
      перечень «что удаляется / что остаётся», привязка из privacy §12
      и ОТРИЦАТЕЛЬНЫЙ чек на обещания тотального удаления.
  LTD — юрблок SKIPI LTD (опубликован 03.09) на месте.
  G — щели, вскрытые мутациями (№200, 05.09): индексируемость и
      видимость витрины, нижний порог слов, Paddle в privacy, страны
      по всему сайту, вывод множества страниц из rglob, sitemap ↔ файлы.

Принцип «МАЛО на экране» проверяется механически: бюджет слов на
вход и на каждую сцену.

Запуск:  python3 tests/check_html.py   (exit 0 = все PASS)
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ASSISTANT = "https://assistant.skipi.app"
# owner 08.12.2026 (дело 612; канон п.13): человек начинает в account.skipi.app,
# assistant.skipi.app ему не показывается; глава об ассистенте ведёт на /ai/.
ACCOUNT = "https://account.skipi.app/"
AI_PAGE = "/ai/"

# Язык сайта = АНГЛИЙСКИЙ и только он (owner-решение 03.09).
# Живой контент: корень / и /story/ (+ зеркало /en/ и /en/story/).
# Неанглийские адреса — заглушки-редиректы, они проверяются группой R.

# локаль -> (входная, story, ссылка на story, lang-атрибут)
LOCALES = {
    "root": ("index.html", "story/index.html", "/story/", "en"),
    "en":   ("en/index.html", "en/story/index.html", "/en/story/", "en"),
}

START_LABEL = {
    "root": "Start using",
    "en":   "Start using",
}
# Развилка в hero (№135, owner-уточнение 14.08, вторая итерация):
# одна фраза-приглашение «Start using Skipi as:» (лид-строка) + три
# равноправные роль-кнопки прямо в hero (перенос секции .paths,
# не дубль). hi/id/tl — не участвуют.
FORK_LOCALES = ("root", "en")
# owner 28.11.2026 (дело № 298): роль-кнопки ведут не в SaaS, а на страницы-
# презентации по типу профиля; в их конце — создать профиль или войти.
FORK_HREFS = ("/seafarer/", "/crewing/", "/chartering/")
FORK_LEAD = {
    "root": "Start using Skipi as",
    "en":   "Start using Skipi as",
}
# лейблы ролей проверяются как точный текст ссылки (">…<"), иначе
# «Seafarer» ложно совпадает с kicker «United Seafarers»
FORK_ROLES = {
    "root": ("Seafarer", "Crewing", "Chartering"),
    "en":   ("Seafarer", "Crewing", "Chartering"),
}
# I1 (owner-решение 14.08): допустимые href для .cta — РОВНО эти три
# SaaS-входа, не «любая ссылка».
CTA_ALLOWED = set(FORK_HREFS) | {ACCOUNT, AI_PAGE}

WHATIS_LABEL = {
    "root": "What is Skipi",
    "en":   "What is Skipi",
}

# identity-канон ассистента (DECISIONS 2026-08-05 (10)):
# специализированный ИИ под судоходство, создан капитаном Тимуром
# Рудовым на основе коллективного опыта моряков.
IDENTITY = {
    "root": ("purpose-built for shipping", "Tymur Rudov",
             "collective experience of seafarers"),
    "en":   ("purpose-built for shipping", "Tymur Rudov",
             "collective experience of seafarers"),
}

# owner 28.11.2026: «брокер» на витрине заменён на chartering
APPS = ("Seafarer", "Crewing", "Chartering")

CONTOURS = {
    "root": ("seafarer", "crewing", "chartering"),
    "en":   ("seafarer", "crewing", "chartering"),
}

SCENES = ("prologue", "assistant", "apps", "contours", "start")

# бюджеты слов: сдержанность как механический инвариант
# 22.12.2026 (дело 964): владелец выбрал двухколоночный макет № 3 — у каждой роли в карточке подпись в четыре-шесть слов и строка
# «Already have an account? Log in»; вход остаётся одним экраном, запас слов поднят с 40 до 60.
ENTRY_WORD_BUDGET = 60   # <main> входной страницы
SCENE_WORD_BUDGET = 60   # каждая сцена story

# разрешённые внешние хосты (href/src). Новых CDN не появляется.
ALLOWED_HOSTS = {
    "assistant.skipi.app",
    # вход в Skipi веб и кабинет аккаунта (owner 27–28.11.2026, канон п.13)
    "account.skipi.app",
    # страница курсов академии (owner 18.12.2026: с сайта к курсам не вело ничего)
    "academy.skipi.app",
    # список проектов Skipi (owner 22.12.2026: в шапке главной «What is Skipi» и «Projects»)
    "projects.skipi.app",
    "skipi.app",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
}
# Точечное разрешение ОДНОЙ ссылки, а не хоста (owner 05.09, сигнал
# легитимности Android): страница Skipi Seafarer в Google Play. Хост
# play.google.com в ALLOWED_HOSTS НЕ добавляется — чужой app-id и любой
# <script src> с этого хоста по-прежнему краснеют по I2.
PLAY_URL = "https://play.google.com/store/apps/details?id=app.skipi.seafarer"
# Публичная витрина разработчика: ведёт со входной страницы не на один
# продукт, а на все приложения аккаунта. Google обслуживает рабочий URL
# под текущим публичным именем SKIPI LTD. Старый slug Tymur Rudov
# после завершения переименования возвращает 404.
PLAY_DEVELOPER_URL = "https://play.google.com/store/apps/developer?id=SKIPI+LTD"
# Вторая точечная ссылка (owner 09.09, после FACT публикации 0.4.190 в
# App Store, DECISIONS (432)): страница Skipi Seafarer в App Store без
# кода страны. Хост apps.apple.com в ALLOWED_HOSTS НЕ добавляется — чужой
# id и любой <script src> с этого хоста краснеют по I2.
APPSTORE_URL = "https://apps.apple.com/app/skipi-seafarer/id6782521461"
# Публичная витрина разработчика Apple с Skipi Seafarer и BNWAS.
APPSTORE_DEVELOPER_URL = "https://apps.apple.com/us/developer/tymur-rudov/id1890889225"
# Третья точечная ссылка (owner 10.09): страница компании в LinkedIn.
# Адрес получен ОТ ВЛАДЕЛЬЦА дословно и проверен живым запросом (200).
# Хост www.linkedin.com в ALLOWED_HOSTS НЕ добавляется — только этот URL:
# чужая страница LinkedIn на витрине уводит клиентов не туда.
LINKEDIN_URL = "https://www.linkedin.com/company/skipi-maritime"
ALLOWED_LINKS = {
    PLAY_URL,
    PLAY_DEVELOPER_URL,
    APPSTORE_URL,
    APPSTORE_DEVELOPER_URL,
    LINKEDIN_URL,
}


def link_to(html: str, url: str):
    """Ссылка на точный URL + её ДОСТУПНОЕ ИМЯ. Раньше A7/A8 проверяли
    текст ссылки, но 10.09 владелец заменил надписи официальными значками
    («хочу чтобы были значки»), и текста внутри <a> больше нет. Проверка
    не ослаблена, а усилена: теперь требуется имя, которое прочитает
    скринридер, — aria-label ссылки либо alt картинки внутри неё."""
    m = re.search(r'<a\b([^>]*?)href="%s"([^>]*)>(.*?)</a>' % re.escape(url), html, re.S)
    if not m:
        return None
    attrs = m.group(1) + m.group(2)
    inner = m.group(3)
    cls = re.search(r'class="([^"]*)"', attrs)
    aria = re.search(r'aria-label="([^"]*)"', attrs)
    alt = re.search(r'<img[^>]*\balt="([^"]*)"', inner)
    text = re.sub(r'<[^>]+>', '', inner).strip()
    name = (aria.group(1) if aria else "") or (alt.group(1) if alt else "") or text
    return {"class": cls.group(1) if cls else "", "name": name.strip(), "inner": inner}

results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if not ok and detail:
        line += f" — {detail}"
    print(line)


def read(rel: str) -> str:
    p = ROOT / rel
    if not p.is_file():
        return ""
    return p.read_text(encoding="utf-8")


def strip_text(html: str) -> str:
    """Видимый текст: без script/style/тегов/entities."""
    html = re.sub(r"<script\b.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style\b.*?</style>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    html = re.sub(r"<[^>]+>", " ", html)
    html = re.sub(r"&[a-z#0-9]+;", " ", html)
    return html


def word_count(html: str) -> int:
    return len([w for w in strip_text(html).split()
                if any(ch.isalnum() for ch in w)])


def section_of(html: str, sec_id: str) -> str:
    """Фрагмент <section ... id="sec_id" ...> до </section>."""
    m = re.search(r'<section\b[^>]*\bid="%s"' % re.escape(sec_id), html)
    if not m:
        return ""
    return html[m.start():].split("</section>", 1)[0]


def main_of(html: str) -> str:
    m = re.search(r"<main\b[^>]*>", html)
    if not m:
        return ""
    return html[m.end():].split("</main>", 1)[0]


def external_hosts(html: str):
    hosts = set()
    for attr, url in re.findall(r'(href|src)="(https?://[^"]+)"', html):
        if attr == "href" and url in ALLOWED_LINKS:   # exact-URL, не хост
            continue
        hosts.add(url.split("://", 1)[1].split("/", 1)[0].lower())
    return hosts


for loc, (entry_rel, story_rel, story_href, lang) in LOCALES.items():
    entry = read(entry_rel)
    story = read(story_rel)

    # ── Группа A: вход ──────────────────────────────────────────────
    check(f"A1[{loc}] входная существует: {entry_rel}", bool(entry))
    check(f"A2[{loc}] lang=\"{lang}\"",
          f'lang="{lang}"' in entry.split(">", 2)[1] + ">"
          if entry else False,
          "нет lang в <html>")
    entry_main = main_of(entry)
    # действие 1: на fork-локалях — роль-кнопка моряка (точный текст
    # ссылки), на остальных — прежняя одиночная CTA (№135, owner 14.08)
    if loc in FORK_LOCALES:
        act1_label = FORK_ROLES[loc][0]
        act1_ok = (f'href="{FORK_HREFS[0]}"' in entry_main
                   and f">{act1_label}<" in entry_main)
    else:
        act1_label = START_LABEL[loc]
        act1_ok = (f'href="{ASSISTANT}"' in entry_main
                   and act1_label in entry_main)
    check(f"A3[{loc}] действие 1: «{act1_label}» → вход моряка", act1_ok)
    check(f"A4[{loc}] действие 2: «{WHATIS_LABEL[loc]}» → {story_href}",
          f'href="{story_href}"' in entry_main
          and WHATIS_LABEL[loc] in entry_main)
    wc = word_count(entry_main)
    check(f"A5[{loc}] вход лёгкий: <main> ≤ {ENTRY_WORD_BUDGET} слов "
          f"(факт {wc})", 0 < wc <= ENTRY_WORD_BUDGET)
    check(f"A6[{loc}] вход подключает journey.css",
          "/assets/journey.css" in entry)
    # A7 (owner 11.09): значок Google Play на входной странице ведёт на
    # публичную витрину разработчика со всеми приложениями аккаунта, а не
    # на карточку одного приложения. Это НЕ .cta (I1 держит ровно три
    # SaaS-входа). Точечный exact-URL не расширяет allowlist всего хоста.
    _a7 = link_to(entry_main, PLAY_DEVELOPER_URL)
    check(f"A7[{loc}] Google Play в <main>: ссылка на PLAY_DEVELOPER_URL, доступное имя "
          "называет все приложения в Google Play, класс не .cta",
          bool(_a7) and "Google Play" in _a7["name"]
          and "all apps" in _a7["name"].lower()
          and "cta" not in _a7["class"]
          and PLAY_URL not in entry_main,
          "нет ссылки на PLAY_DEVELOPER_URL, её имя не называет Google Play, или у неё .cta"
          + (f" — имя: {_a7['name']!r}, класс: {_a7['class']!r}" if _a7 else ""))
    # A8 (owner 11.09): значок App Store ведёт на публичную витрину
    # разработчика со всеми приложениями аккаунта, а не на карточку
    # Seafarer. Play-ссылка A7 остаётся.
    _a8 = link_to(entry_main, APPSTORE_DEVELOPER_URL)
    check(f"A8[{loc}] App Store в <main>: ссылка на APPSTORE_DEVELOPER_URL, доступное имя "
          "называет все приложения в App Store, класс не .cta",
          bool(_a8) and "App Store" in _a8["name"]
          and "all apps" in _a8["name"].lower()
          and "cta" not in _a8["class"]
          and APPSTORE_URL not in entry_main,
          "нет ссылки на APPSTORE_DEVELOPER_URL, её имя не называет App Store, или у неё .cta"
          + (f" — имя: {_a8['name']!r}, класс: {_a8['class']!r}" if _a8 else ""))

    # ── Группа S: путешествие ──────────────────────────────────────
    check(f"S1[{loc}] story существует: {story_rel}", bool(story))
    for sc in SCENES:
        sec = section_of(story, sc)
        okwc = word_count(sec)
        check(f"S2[{loc}] сцена «{sc}»: есть и ≤ {SCENE_WORD_BUDGET} "
              f"слов (факт {okwc})",
              bool(sec) and 0 < okwc <= SCENE_WORD_BUDGET)

    asec = section_of(story, "assistant")
    check(f"S3[{loc}] глава ИИ-помощник: identity-канон {IDENTITY[loc]}",
          bool(asec) and all(s in asec for s in IDENTITY[loc]))
    # S8 (owner 08.12.2026, дело 612): ни одна ссылка входа и story не ведёт
    # человека на assistant.skipi.app (канон п.13)
    check(f"S8[{loc}] вход и story без ссылок на assistant.skipi.app",
          ASSISTANT not in entry and ASSISTANT not in story)

    psec = section_of(story, "apps")
    check(f"S4[{loc}] глава Приложения: Seafarer/Crewing/Chartering "
          f"+ /downloads",
          bool(psec) and all(a in psec for a in APPS)
          and 'href="/downloads' in psec)

    csec = section_of(story, "contours")
    check(f"S5[{loc}] глава Контуры: три роли {CONTOURS[loc]}",
          bool(csec) and all(c in csec.lower() for c in CONTOURS[loc]))

    ssec = section_of(story, "start")
    check(f"S6[{loc}] финал: «{START_LABEL[loc]}» → account.skipi.app",
          bool(ssec) and f'href="{ACCOUNT}"' in ssec
          and START_LABEL[loc] in ssec)

    check(f"S7[{loc}] из любой точки шаг «начать»: постоянная "
          f"cta-ссылка в шапке story",
          bool(story) and f'href="{ACCOUNT}"' in
          (story.split("</header>", 1)[0] if "</header>" in story else ""))

    # ── Группа I (по-локально): CTA и внешние хосты ────────────────
    for rel, html in ((entry_rel, entry), (story_rel, story)):
        ctas = re.findall(r'<a\b[^>]*class="[^"]*cta[^"]*"[^>]*>', html)
        hrefs = [m.group(1) for c in ctas
                 for m in [re.search(r'href="([^"]+)"', c)] if m]
        cta_ok = (bool(ctas) and len(hrefs) == len(ctas)
                  and all(h in CTA_ALLOWED for h in hrefs))
        check(f"I1[{loc}] {rel}: каждый .cta → страница профиля, "
              f"account.skipi.app или /ai/ ({len(ctas)} шт.)",
              cta_ok)
        bad = external_hosts(html) - ALLOWED_HOSTS
        check(f"I2[{loc}] {rel}: без новых внешних CDN",
              bool(html) and not bad, f"лишние хосты: {sorted(bad)}")

# ── Группа P: развилка в HERO (№135; owner-уточнение 14.08) ───────
# Owner (вторая итерация, дословно): «стильная развилка start using
# skipi as: seafarer, crewing manager, broker». Форма: лид-строка
# + три равноправные роли → входы в SaaS: моряк → assistant,
# крюинг-менеджер и брокер → веб-кабинеты.
# Локали: корень + en (сайт англоязычный, owner 03.09).
for loc in FORK_LOCALES:
    page = LOCALES[loc][0]
    html = read(page)
    hero = main_of(html)
    ok = (all(f'href="{u}"' in hero for u in FORK_HREFS)
          and FORK_LEAD[loc] in hero
          and all(f">{r}<" in hero for r in FORK_ROLES[loc]))
    check(f"P1[{loc}] {page}: hero-развилка — лид «{FORK_LEAD[loc]}» "
          f"+ 3 типа профиля → 3 страницы-презентации", ok)
    check(f"P2[{loc}] {page}: отдельной секции .paths ниже hero нет "
          f"(перенос, не дубль)", bool(html) and 'class="paths"' not in html)

# ── Группа L: единственный язык сайта = EN (owner 03.09) ───────────
SITE = "https://skipi.app"


def canonical_of(html: str) -> str:
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return m.group(1) if m else ""


def og_url_of(html: str) -> str:
    m = re.search(r'<meta property="og:url" content="([^"]+)"', html)
    return m.group(1) if m else ""


def hreflangs_of(html: str) -> dict:
    return dict(re.findall(
        r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', html))


root = read("index.html")
root_story = read("story/index.html")
en = read("en/index.html")
en_story = read("en/story/index.html")

check("L1 корень = EN: canonical и og:url корня — https://skipi.app/",
      canonical_of(root) == f"{SITE}/" and og_url_of(root) == f"{SITE}/",
      f"canonical={canonical_of(root)} og:url={og_url_of(root)}")

hl = hreflangs_of(root)
check("L2 hreflang корня: только en → корень и x-default → корень",
      hl == {"en": f"{SITE}/", "x-default": f"{SITE}/"}, f"факт: {hl}")

check("L3 /story/ = EN: canonical/og:url → /story/, hreflang только "
      "en → /story/ и x-default → /story/",
      canonical_of(root_story) == f"{SITE}/story/"
      and og_url_of(root_story) == f"{SITE}/story/"
      and hreflangs_of(root_story) == {"en": f"{SITE}/story/",
                                       "x-default": f"{SITE}/story/"},
      f"факт: {hreflangs_of(root_story)}")

check("L4 /en/ — зеркало корня: canonical → корень, /en/story/ → /story/",
      canonical_of(en) == f"{SITE}/"
      and canonical_of(en_story) == f"{SITE}/story/",
      f"факт: {canonical_of(en)}, {canonical_of(en_story)}")

check("L5 /en/story/ — зеркало: hreflang только en и x-default → /story/",
      hreflangs_of(en_story) == {"en": f"{SITE}/story/",
                                 "x-default": f"{SITE}/story/"},
      f"факт: {hreflangs_of(en_story)}")


# ── Группа R: прежние языковые адреса → редирект на английский ─────
# owner 03.09: неанглийские страницы не удаляем, а перенаправляем —
# внешние ссылки и поисковая выдача не ломаются.
REDIRECTS = {
    # прежние языковые адреса → английская версия (owner 03.09, решение 1)
    "ru/index.html": "/",
    "tl/index.html": "/",
    "hi/index.html": "/",
    "id/index.html": "/",
    "ru/story/index.html": "/story/",
    "hi/story/index.html": "/story/",
    "id/story/index.html": "/story/",
    # owner 08.12.2026 (дело 612): /for-companies/ и /presentation/ описывали
    # отдельные приложения, токены и Broker — сняты до переписывания под одно
    # приложение Skipi; текст в истории git. /en/-двойники ведут сразу на главную.
    "en/for-companies/index.html": "/",
    "en/presentation/index.html": "/",
    "for-companies/index.html": "/",
    "presentation/index.html": "/",
}
for page, target in REDIRECTS.items():
    html = read(page)
    ok = (bool(html)
          and f'content="0; url={target}"' in html
          and f'<link rel="canonical" href="{SITE}{target}">' in html
          and f'href="{target}"' in html          # видимая ссылка
          and 'lang="en"' in html.split(">", 2)[1] + ">")
    check(f"R1 {page}: meta-refresh + canonical + видимая ссылка → "
          f"{target}, lang=\"en\"", ok)

# зеркало корня /en/ и /en/story/ остаётся содержательным (canonical
# на корень) — редиректами его не трогали
EN_MIRROR = ("en/index.html", "en/story/index.html")
check("R2 зеркало /en/ и /en/story/ живое, не заглушка",
      all(k not in REDIRECTS and "http-equiv=\"refresh\"" not in read(k)
          for k in EN_MIRROR))

# ── Группа T: сняты до переписывания (owner 08.12.2026, дело 612) ─
# Прежде (owner 03.09) здесь держались содержательные /for-companies/ и
# /presentation/. Теперь они заглушки-переходы (группа R) и вне sitemap.
for url in ("/for-companies/", "/presentation/", "/en/for-companies/", "/en/presentation/"):
    check(f"T1 sitemap: {url} нет (страница снята, дело 612)",
          f"<loc>{SITE}{url}</loc>" not in read("sitemap.xml"))


# ── Группа X: сайт англоязычный (owner 03.09) ──────────────────────
HTML_FILES = sorted(pp.relative_to(ROOT).as_posix()
                    for pp in ROOT.rglob("*.html")
                    if ".git" not in pp.parts)
check("X0 обход страниц непустой", len(HTML_FILES) > 10,
      f"найдено {len(HTML_FILES)}")

# Хвост закрыт owner-решением 03.09 «английский на главный адрес»:
# /for-companies/ и /presentation/ теперь сами английские, исключений
# из этой проверки больше нет — ни одной страницы с переключателем.
switcher = [f for f in HTML_FILES
            if 'class="langs"' in read(f) or 'lang-link' in read(f)
            or 'lang-switch' in read(f)]
check("X1 переключателя языков нет ни на одной странице (без исключений)",
      not switcher, f"остался на: {switcher}")

NON_EN = ("ru", "tl", "hi", "id")
bad_hl = {f: [c for c in hreflangs_of(read(f)) if c in NON_EN]
          for f in HTML_FILES}
bad_hl = {f: v for f, v in bad_hl.items() if v}
check("X2 hreflang-альтернатив неанглийских версий нет "
      "(только en / x-default)", not bad_hl, f"факт: {bad_hl}")

CYRILLIC = set(range(0x0400, 0x0460)) | {0x0451, 0x0401}
ru_pages = sorted(f for f in HTML_FILES
                  if '<html lang="ru"' in read(f)
                  or any(ord(ch) in CYRILLIC for ch in read(f)))
check("X4 русских страниц не осталось: ни <html lang=\"ru\">, "
      "ни кириллицы ни в одном HTML (owner 03.09 — «пока только "
      "английский язык»)", not ru_pages, f"осталось: {ru_pages}")

check("X3 мёртвых стилей переключателя нет ни в одном CSS "
      "(.langs / .lang-switch / .lang-link)",
      not [c for c in ("assets/journey.css", "assets/localized-home.css")
           if any(t in read(c)
                  for t in (".langs", ".lang-switch", ".lang-link"))])

# ── Группа I (глобально) ───────────────────────────────────────────
css = read("assets/journey.css")
check("I3 светлая тема: journey.css задаёт color-scheme: light + белый фон",
      "color-scheme: light" in css and "#ffffff" in css)
check("I4 тёмная тема не задана по умолчанию: в journey.css нет "
      "prefers-color-scheme: dark",
      bool(css) and "prefers-color-scheme: dark" not in css)

downloads = read("downloads/index.html")
check("I5 downloads жив и не тронут этой волной",
      bool(downloads) and "Seafarer" in downloads)

sitemap = read("sitemap.xml")
check("I6 sitemap: английские story-URL на месте",
      all(f"<loc>https://skipi.app{h}</loc>" in sitemap
          for h in ("/", "/story/", "/en/story/")))
check("I7 sitemap: ни неанглийских адресов, ни /en/-двойников "
      "переехавших страниц",
      not [h for h in ("/ru/", "/tl/", "/hi/", "/id/", "/ru/story/",
                       "/hi/story/", "/id/story/",
                       "/en/for-companies/", "/en/presentation/")
           if f"<loc>https://skipi.app{h}</loc>" in sitemap])

# ── Группа SUP: страница поддержки (2026-08-17, переписана 05.09) ──
# Прежняя редакция страницы объявляла ВТОРОЙ платёжный канал на домене
# продавца: PayPal-donate на ЛИЧНЫЙ адрес и Patreon-рекуррент, при том
# что продавец — SKIPI LTD. Перед подачей в Paddle канал снят целиком
# (BACKLOG №198, DECISIONS (234)), а SUP2/SUP3 ИНВЕРТИРОВАНЫ: сторож
# страницы сохранён, но теперь он сторожит отсутствие, а не наличие.
PATREON = "https://patreon.com/Capt_Tymur"
support = read("support/index.html")
check("SUP1 support/index.html существует", bool(support))
check("SUP2 PayPal-донат снят: ни donate-URL, ни paypal.me, ни слова "
      "paypal на странице поддержки (инвертирован 05.09)",
      bool(support) and "paypal" not in support.lower())   # донат-ссылка содержала личный адрес — сторожим слово целиком
check("SUP3 Patreon снят: ни ссылки, ни упоминания "
      "(инвертирован 05.09)",
      bool(support) and PATREON not in support
      and "patreon" not in support.lower())
forbidden = ("USDT", "Bybit", "IBAN", "SWIFT")
hit = [w for w in forbidden if w.lower() in support.lower()]
check("SUP4 нет USDT/Bybit/IBAN/SWIFT",
      bool(support) and not hit, f"запрещённые слова: {hit}")
check("SUP5 sitemap: https://skipi.app/support/",
      "https://skipi.app/support/" in sitemap)
check("SUP6 светлая тема + accent #007a86 + Inter",
      bool(support)
      and "color-scheme: light" in support
      and "#007a86" in support
      and "Inter" in support)
for page, label in (("index.html", "Support"),
                    ("en/index.html", "Support")):
    html = read(page)
    check(f"SUP7 {page}: футер quiet-ссылка «{label}» → /support/",
          f'href="/support/"' in html and label in html)

# ── PAY7: второго платёжного канала нет НИГДЕ на домене продавца ───
# Отрицательная проверка по всему сайту, а не по одной странице:
# ревьюер платёжной платформы смотрит домен целиком. Заменяет прежние
# положительные SUP2/SUP3 (BACKLOG №198).
PAY_BANNED = ("paypal", "patreon", "donate")
pay_hits = {}
for f in HTML_FILES:
    low = read(f).lower()
    found = [w for w in PAY_BANNED if w in low]
    if found:
        pay_hits[f] = found
sm_low = read("sitemap.xml").lower()
sm_found = [w for w in PAY_BANNED if w in sm_low]
if sm_found:
    pay_hits["sitemap.xml"] = sm_found
check("PAY7 второго платёжного канала на сайте нет: ни paypal, ни "
      "patreon, ни donate ни в одном .html, ни в sitemap.xml",
      not pay_hits, f"найдено: {pay_hits}")


# ── Группа PAY: витрина продавца перед подачей в Paddle (№198) ─────
# Ревьюер платёжного комплаенса ищет глазами три вещи: страницу цены,
# страницу возвратов и коммерческий раздел в Terms с merchant of
# record. Проверяем их механически, включая щели, из-за которых сьют
# остался бы зелёным при сломанной работе (§K карточки).
PAY_PAGES = {
    "pricing/index.html": "/pricing/",
    "refunds/index.html": "/refunds/",
}
pricing = read("pricing/index.html")
refunds = read("refunds/index.html")

for page, url in PAY_PAGES.items():
    html = read(page)
    head = html.split(">", 2)[1] + ">" if html else ""
    ok = (bool(html)
          and 'lang="en"' in head
          and canonical_of(html) == f"{SITE}{url}"
          and og_url_of(html) == f"{SITE}{url}"
          and hreflangs_of(html) == {"en": f"{SITE}{url}",
                                     "x-default": f"{SITE}{url}"}
          and "http-equiv=\"refresh\"" not in html)
    check(f"PAY1 {page}: содержательная страница на {url} "
          f"(lang=\"en\", canonical/og:url/hreflang → {url})", ok,
          f"canonical={canonical_of(html)} og:url={og_url_of(html)} "
          f"hreflang={hreflangs_of(html)}")

# сверяем ВИДИМЫЙ текст, а не сырой html: иначе строку вроде
# «Merchant of Record» достаточно оставить в <meta description>, и
# проверка промолчит при пустой странице (поймано на adversarial-
# прогоне 05.09 — мутация тела прошла мимо теста).
pricing_text = strip_text(pricing)
refunds_text = strip_text(refunds)

# 05.09-II (три SKU): пины стали фразами, а не словами — «$10» и «per
# seat» оставались зелёными при «Assistant — $5» рядом с «Broker — $10».
# 06.09 (живой каталог Paddle): цена всех трёх позиций = $11.45/мес,
# налог ВКЛЮЧЁН, слово «seat» из названий убрано владельцем (зарезервировано
# под будущий групповой тариф), а платная позиция ассистента называется в
# каталоге «Skipi Seafarer — Premium», не «Skipi Assistant». Paddle требует
# совпадения витрины с каталогом — поэтому имена SKU пинятся тоже.
# Merchant of record в обеих формах: §7 плана вводит строчную в подписи о
# биллинге, раздел «Who you buy from» держит прописную; уронить любую —
# красный. «free tier» — обещание бесплатного уровня с дневным лимитом
# (владелец: платный = без лимита).
# 17.12.2026 (дело 612, слово владельца «612 · цены — 1»): боевой каталог Paddle — Crewing и Chartering по USD 19.99
# в месяц, налог СВЕРХУ (tax_mode external); платной подписки ассистента в продаже нет; «Broker» называется Chartering.
PRICING_MUST = ("USD 19.99 per month", "Skipi Seafarer",
                "Skipi Crewing", "Skipi Chartering",
                "14-day trial", "merchant of record",
                "Merchant of Record", "Paddle", "Cancel anytime")
PRICING_GONE = ("11.45", "Broker", "Premium", "tax included")
missing = [t for t in PRICING_MUST if t not in pricing_text]
stale = [t for t in PRICING_GONE if t in pricing]
check("PAY2 /pricing/ (видимый текст): USD 19.99 per month, имена как в "
      "каталоге Paddle (Seafarer, Crewing, Chartering), триал, merchant of "
      f"record (обе формы), Paddle, Cancel anytime {PRICING_MUST}; прежних "
      f"цены и названий нет в полном html {PRICING_GONE}",
      bool(pricing) and not missing and not stale, f"нет: {missing}; осталось: {stale}")

REFUNDS_MUST = ("14 days", "full refund", "Paddle", "info@skipi.app")
missing = [t for t in REFUNDS_MUST if t not in refunds_text]
check("PAY3 /refunds/ (видимый текст): срок, полный возврат, Paddle, "
      f"адрес {REFUNDS_MUST}",
      bool(refunds) and not missing, f"нет: {missing}")

terms = read("terms.html")
TERMS_MUST = ("Merchant of Record", "Paddle.com", "refund", "renew",
              "cancel", "VAT")
missing = [t for t in TERMS_MUST if t not in strip_text(terms)]
nums = [int(n) for n in re.findall(r"<h2>(\d+)\.", terms)]
numbering_ok = nums == list(range(1, len(nums) + 1)) and len(nums) == 22
check("PAY4 terms.html: коммерческий блок есть "
      f"{TERMS_MUST} и разделы идут подряд 1..22 без пропусков и "
      f"дублей (факт {nums})",
      bool(terms) and not missing and numbering_ok,
      f"нет: {missing}; нумерация: {nums}")

in_sitemap = [u for u in PAY_PAGES.values()
              if f"<loc>{SITE}{u}</loc>" not in sitemap]
not_linked = [u for u in PAY_PAGES.values()
              for f in ("index.html", "en/index.html")
              if f'href="{u}"' not in read(f)]
check("PAY5 /pricing/ и /refunds/: обе в sitemap.xml и обе слинкованы "
      "из футера входной страницы (root и en)",
      not in_sitemap and not not_linked,
      f"нет в sitemap: {in_sitemap}; не слинковано: {sorted(set(not_linked))}")

# витрина и инвесторская страница не должны называть разные цены за
# одно и то же место — расхождение ловится механически, не глазами
invest = read("invest/index.html")
# 06.09: цена дробная ($11.45) — регэксп читает и копейки, иначе «$11.45»
# схлопывалось бы в «11» и пин прошёл бы при любой копеечной подмене.
PRICE = "19.99"
PRICE_RE = re.compile(r"(?:Chartering|Crewing)[^.<]{0,80}?(?:\$|USD\s)(\d+(?:\.\d+)?)")
pricing_prices = set(PRICE_RE.findall(pricing))
invest_prices = set(PRICE_RE.findall(invest))
check("PAY6 цена Chartering/Crewing на /pricing/ и в /invest/ совпадает "
      f"(обе USD {PRICE}; факт pricing={sorted(pricing_prices)} "
      f"invest={sorted(invest_prices)})",
      pricing_prices == {PRICE} and invest_prices == {PRICE})

check("PAY8 /support/ — настоящая поддержка: info@skipi.app + ссылки "
      "на /pricing/ и /refunds/",
      bool(support) and "info@skipi.app" in support
      and 'href="/pricing/"' in support
      and 'href="/refunds/"' in support)

# /invest/ стоит в выдаче и спорит с витриной: объявляет четвёртую цену
# «PRO ($5/mo)», которую нельзя купить, и рядом печатает «Paying: 0 ·
# Revenue: $0». Страница остаётся доступной по прямой ссылке для
# инвесторов — из индекса и sitemap она убрана (§F карточки №198).
invest_robots = re.search(r'<meta name="robots" content="([^"]+)"', invest)
invest_robots = invest_robots.group(1).replace(" ", "").lower() \
    if invest_robots else ""
check("PAY9 /invest/ вне индексации: noindex в <meta robots> и нет "
      f"в sitemap.xml (факт robots=\"{invest_robots}\")",
      "noindex" in invest_robots
      and f"<loc>{SITE}/invest/</loc>" not in sitemap)

# Строка приоритетных рынков перечисляла страны поимённо, включая
# Россию, в одном документе с обязательством не нарушать санкции —
# для платёжного андеррайтинга самая дорогая строка на сайте.
# OWNER 05.09: «приоритетный рынок не Россия. Если можно, я бы
# воздержался от этого» → перечисление убрано целиком, юридическая
# функция абзаца сохранена. Тест сторожит, чтобы список не вернулся.
# Georgia в privacy §9 — это НЕ целевой рынок, а раскрытие места
# фактической обработки данных, и оно обязано остаться.
COUNTRY_LIST = ("Russia", "Ukraine", "India", "Philippines",
                "Indonesia", "Sri Lanka")
country_hits = {}
for page in ("terms.html", "privacy.html"):
    found = [c for c in COUNTRY_LIST if c in read(page)]
    if found:
        country_hits[page] = found
check("PAY10 terms.html и privacy.html: приоритетные рынки без "
      f"перечисления стран и без слова Russia {COUNTRY_LIST}",
      not country_hits, f"найдено: {country_hits}")

# Оба юрдокумента содержательно изменены 05.09 (коммерческие разделы
# в terms, Paddle в privacy §8, строка рынков в обоих). Протухшая
# строка «Last updated» на политике — заметный дефект для платёжного
# ревью, поэтому дата закреплена тестом, а не памятью.
# 24.11.2026: в privacy §8/§11 добавлена передача данных ИИ-ассистенту,
# которого подключает сам пользователь (страница /ai/) — дата политики
# сдвинута; terms не менялись.
LAST_UPDATED = {"terms.html": "Last updated: December 24, 2026",
                "privacy.html": "Last updated: December 24, 2026"}
stale = [f for f, line in LAST_UPDATED.items() if line not in read(f)]
check(f"PAY11 terms.html и privacy.html: строка даты обновлена "
      f"(«{LAST_UPDATED}»)", not stale, f"протухло: {stale}")
check("AI1 /ai/: страница коннектора называет адрес, вход и отключение, "
      "а политика ссылается на неё",
      all(s in read("ai/index.html") for s in (
          "https://mcp.skipi.app/mcp", "Linked devices", "/privacy.html"))
      and "/ai/" in read("privacy.html") and "/ai/" in read("sitemap.xml"))
# Дело 821 (24.12.2026): первым 100 аккаунтам «Фрахтования» первый год бесплатен (дело 977), форма регистрации называет
# год — страница коннектора не должна обещать новому аккаунту только 14 дней.
check("AI2 /ai/: новому аккаунту Chartering назван бесплатный первый год для первых 100 и 14 дней после них",
      "first 100 Chartering accounts get the first year free" in read("ai/index.html")
      and "it starts with a 14-day trial" not in read("ai/index.html"))

# Витрина называла Skipi Assistant просто «free» и не упоминала PRO,
# тогда как PRO продавался тем же PayPal-флоу (флот: paid_price_usd=5
# при enabled=true, webapp/pro.py), а /invest/ печатал «PRO ($5/mo)».
# Платный продукт, названный бесплатным, — ровно то расхождение
# витрины и продукта, которое ищет платёжный андеррайтинг. Первая
# редакция PAY12 (05.09-I) держала на /pricing/ оговорку «not on sale
# while we move to Paddle».
# OWNER 05.09 (DECISIONS (258)): «PRO снимается совсем» → упоминания
# сняты с /pricing/ и /invest/ (включая JSON-LD), а PAY12 ИНВЕРТИРОВАН
# И ГЛОБАЛЕН: слово «PRO» (отдельное слово, регистр учитывается —
# «pro», «PropertyValue» не считаются) = 0 вхождений в ПОЛНОМ html
# каждого файла сайта, не только в видимом тексте: JSON-LD /invest/
# читают роботы.
PRO_WORD = re.compile(r"\bPRO\b")
pro_hits = {f: len(PRO_WORD.findall(read(f))) for f in HTML_FILES}
pro_hits = {f: n for f, n in pro_hits.items() if n}
check("PAY12 слова «PRO» нет ни в одном html сайта (полный html, включая "
      "JSON-LD; owner 05.09 — «PRO снимается совсем»)",
      not pro_hits, f"найдено: {pro_hits}")

# PAY13 (owner 09.09, DECISIONS (432)): Seafarer опубликован в App Store —
# формула «in App Store review» (/invest/: JSON-LD, абзац, таблица) стала
# ложью. Сторож глобален и по ПОЛНОМУ html, как PAY12: JSON-LD читают
# роботы. Регистр учитывается.
REVIEW_PHRASE = "App Store review"
review_hits = {f: read(f).count(REVIEW_PHRASE) for f in HTML_FILES}
review_hits = {f: n for f, n in review_hits.items() if n}
check("PAY13 «App Store review» нет ни в одном html сайта (полный html, "
      "включая JSON-LD; Seafarer опубликован в App Store 09.09)",
      not review_hits, f"найдено: {review_hits}")

# 05.09-II (три SKU): Skipi Assistant стал платной подпиской ($10/мес без
# дневного лимита), а страница называла его «free» и в lede/meta/og писала
# «free for seafarers». Платный продукт, названный бесплатным, — то самое
# расхождение витрины и продукта, которое ищет платёжный андеррайтинг
# (см. PAY12). Негатив по ПОЛНОМУ html (meta/og мимо strip_text), допустимые
# контексты — ЛИТЕРАЛЬНЫЙ кортеж (не регэксп: «free» после любого слова
# прошёл бы), регистр не учитывается. Код — аудит Супервайзора
# AUDIT-2026-09-05-pricing-three-skus-prep.md §C3.
FREE_OK = ("Seafarer &mdash; free",     # абзац Plans: «Skipi Seafarer &mdash; free.»
           "for seafarers is free",     # lede/meta/og (17.12.2026, дело 612)
           "free trial",
           "first year free")           # 24.12.2026, дело 821: бесплатный год первым 100 аккаунтам
html = read("pricing/index.html")
rest = re.sub(r"<style\b.*?</style>", " ", html, flags=re.S | re.I)
for ok in FREE_OK:
    rest = re.sub(re.escape(ok), " ", rest, flags=re.I)
stray = [re.sub(r"\s+", " ", rest[max(0, m.start()-35):m.end()+12])
         for m in re.finditer(r"\bfree\b", rest, re.I)]
check("PAY13 /pricing/: «free» только у Seafarer и в free trial "
      f"(кортеж {FREE_OK}; полный html)", not stray, f"лишнее: {stray}")

# 05.09-II (три SKU): PAY6 читает цену только в хвосте «Broker|Crewing …
# $N» — «Skipi Assistant &mdash; $5 per month» проходил мимо (аудит §C4,
# MUT5). Глобальный пин: любая сумма `$N` в видимом тексте /pricing/ равна
# 10 и хотя бы одна есть (пустое множество — тоже красный).
pricing_amounts = set(re.findall(r"(?:\$|USD\s)(\d+(?:\.\d+)?)", pricing_text))
check("PAY14 /pricing/ (видимый текст): все суммы на странице = только "
      f"USD {PRICE}, у обоих платных планов (факт {sorted(pricing_amounts)})",
      pricing_amounts == {PRICE}, f"суммы: {sorted(pricing_amounts)}")

# ── PAY15 (06.09): налог ВКЛЮЧЁН в цену, и страница это говорит ───
# Аккаунт Paddle настроен на «Price includes tax»: покупатель платит ровно
# опубликованную сумму. Прежняя редакция витрины и terms §12 обещали
# обратное («shown excluding VAT … added at checkout») — это прямая
# неправда о налоге в платёжных документах, самый дорогой класс
# расхождения для андеррайтинга. Негатив — по ВИДИМОМУ тексту обоих
# документов, позитив — фраза о включённом налоге на каждом из них.
# 17.12.2026 (дело 612): боевые цены Paddle — tax_mode external, налог добавляется при оплате. Сторож перевёрнут:
# лгать теперь значит обещать «налог включён».
TAX_BANNED = ("include VAT and sales tax", "tax included", "includes VAT",
              "nothing is added on top", "inclusive of VAT")
# Позитив требуется от двух документов, которые обязаны объяснить налог;
# НЕГАТИВ — по ВСЕМУ сайту: аудит Супервайзора 06.09 показал, что та же
# ложь, вставленная в /refunds/, оставляла сьют зелёным, пока денилист
# смотрел ровно две страницы.
TAX_MUST = "do not include tax"
TAX_PAGES = ("pricing/index.html", "terms.html")
tax_bad = {}
for page in HTML_FILES:
    hits = [b for b in TAX_BANNED
            if b.lower() in strip_text(read(page)).lower()]
    if hits:
        tax_bad[page] = hits
tax_silent = [page for page in TAX_PAGES
              if TAX_MUST not in strip_text(read(page))]
check(f"PAY15 налог СВЕРХУ: фраза «{TAX_MUST}» есть на {TAX_PAGES}, "
      f"а обещания «налог включён» нет НИ НА ОДНОЙ странице {TAX_BANNED}",
      not tax_bad and not tax_silent,
      f"обещает включённый налог: {tax_bad}; молчит о налоге сверху: {tax_silent}")

# ── PAY16 (06.09): слова «seat» на сайте нет НИГДЕ ───────────────
# OWNER 06.09: «место» снято из названий и текстов — сегодня продаётся
# соло-подписка одному человеку, а слово «место» зарезервировано под
# будущий групповой тариф с оплатой по числу людей. Пока такого тарифа
# нет, «per seat» на витрине = обещание несуществующей модели продажи и
# расхождение с каталогом Paddle. Негатив по ПОЛНОМУ html всех страниц
# (meta/og/JSON-LD мимо strip_text), как PAY12.
SEAT_RE = re.compile(r"\bseats?\b", re.I)
seat_hits = {f: len(SEAT_RE.findall(read(f))) for f in HTML_FILES}
seat_hits = {f: n for f, n in seat_hits.items() if n}
check("PAY16 слова «seat/seats» нет ни в одном html сайта (owner 06.09: "
      "продаётся соло-подписка, «место» зарезервировано под будущий "
      "групповой тариф)", not seat_hits, f"найдено: {seat_hits}")

# ── PAY17 (06.09): одна цена на ВСЁМ сайте, а не только на витрине ─
# Paddle верифицирует продавца сверкой сайта с каталогом, и цену печатает
# не только /pricing/: «$10/mo» жил ещё в /invest/ (включая JSON-LD, его
# читают роботы) и на /for-companies/. PAY6 сверял только две страницы и
# только хвост «Broker|Crewing … $N».
# Первая редакция этой проверки читала только «$N + месяц» и пропускала
# три подмены (аудит Супервайзора 06.09): «USD 10 per month» (сумма без
# знака), «€11.45» (чужая валюта при верной цифре) и «$120 per year»
# (другой период — годовых позиций в каталоге Paddle нет). Теперь
# разбирается ЛЮБАЯ пара «сумма + период»: валюта обязана быть долларом,
# сумма — каталожной, период — месячным.
PRICE_TOKEN = re.compile(
    r"(?P<pre>[$\u20ac\u00a3]|\bUSD\b|\bEUR\b|\bGBP\b)?\s{0,2}"
    r"(?P<amt>\d+(?:[.,]\d{1,2})?)\s{0,2}"
    r"(?P<post>[$\u20ac\u00a3]|\bUSD\b|\bEUR\b|\bGBP\b"
    r"|dollars?|euros?|pounds?)?\s{0,2}"
    r"(?P<per>/\s?(?:mo|month|yr|year)\b|per\s(?:month|year|seat|user|person)"
    r"|a\s(?:month|year)\b|monthly|annually|yearly)", re.I)
MONTHLY_PER = re.compile(r"(?:/\s?mo|/\s?month|per\smonth|a\smonth|monthly)",
                         re.I)
money_bad, money_seen = {}, 0
for f in HTML_FILES:
    for m in PRICE_TOKEN.finditer(strip_text(read(f))):
        money_seen += 1
        cur = (m.group("pre") or m.group("post") or "").upper()
        amt = m.group("amt").replace(",", ".")
        why = []
        if cur not in ("$", "USD", "DOLLAR", "DOLLARS"):
            why.append(f"валюта «{cur or '---'}»")
        if amt != PRICE:
            why.append(f"сумма {amt}")
        if not MONTHLY_PER.fullmatch(m.group("per").strip()):
            why.append(f"период «{m.group('per').strip()}»")
        if why:
            money_bad.setdefault(f, []).append(
                f"{' '.join(m.group(0).split())} -> {', '.join(why)}")
check(f"PAY17 любая пара «сумма + период» в любом html сайта = ${PRICE} в "
      f"долларах и за МЕСЯЦ (найдено пар: {money_seen}; ловит «USD 10 per "
      "month» без знака, «€11.45», «$120 per year» и JSON-LD)",
      not money_bad and money_seen > 0, f"чужие цены: {money_bad}")

# ── PAY18 (06.09): имя SKU стоит РЯДОМ со своей ценой ────────────
# PAY2 держит имена и цену по отдельности, и этого мало: подмена имени
# в заголовке плана оставляла сьют зелёным (имя жило в другой строке,
# слово «Premium» — в lede). Сверка идёт по ЗАГОЛОВКАМ планов (<strong>),
# а не по всей странице: иначе достаточно одной lede-строки «Crewing и
# Broker по $11.45», и абзац плана мог бы остаться вовсе без цены.
SKU_NAMES = ("Skipi Crewing", "Skipi Chartering")
heads = [re.sub(r"\s+", " ", strip_text(h))
         for h in re.findall(r"<strong>(.*?)</strong>", pricing, re.S)]
unpriced = [n for n in SKU_NAMES
            if not any(n in h and f"USD {PRICE}" in h for h in heads)]
check(f"PAY18 /pricing/: каждое имя плана {SKU_NAMES} стоит в заголовке "
      f"своего плана вместе с ценой USD {PRICE}",
      not unpriced, f"без цены рядом: {unpriced}")

# ── PAY19 (06.09): платный план НЕ назван именем приложения ───────
# Строка «Skipi Seafarer — Premium. $11.45 per month» прямо под строкой
# «Skipi Seafarer — free. The desktop and mobile app» читается как платный
# тир САМОГО приложения, продаваемый мимо покупок App Store — Guideline
# 3.1.1, ровно тот реджект, который дом прошёл четыре раза. Apple письменно
# отвечено, что платных функций в приложении нет; покупается безлимит
# ассистента в веб-кабинете, поэтому платный план называется «Skipi
# Assistant — Premium» (это имя пережило три ревью на этой же странице).
# Путь ревьюера до /pricing/ установлен: первый экран → Register →
# assistant.skipi.app → skipi.app → цены, поэтому проверка глобальная:
# (а) «Premium» не стоит вплотную к «Seafarer» ни в одном html,
# (б) ни один заголовок плана со словом «Seafarer» не несёт цены
# (бесплатная строка «Skipi Seafarer — free» цены не содержит и проходит).
def _dash_norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"&[mn]dash;", "\u2014", t))


APP_TIER_RE = re.compile(
    r"Seafarer[\s\u2013\u2014.,:;-]{0,4}Premium"
    r"|Premium[\s\u2013\u2014.,:;-]{0,4}Seafarer", re.I)
tier_hits = {f: APP_TIER_RE.findall(_dash_norm(read(f))) for f in HTML_FILES}
tier_hits = {f: h for f, h in tier_hits.items() if h}
priced_app = [re.sub(r"\s+", " ", strip_text(h))
              for h in re.findall(r"<strong>(.*?)</strong>", pricing, re.S)
              if "Seafarer" in h and "$" in h]
check("PAY19 платный план не назван именем мобильного приложения: "
      "«Seafarer» вплотную к «Premium» нет ни в одном html сайта, и ни "
      "один заголовок плана с «Seafarer» не несёт цены (App Store 3.1.1)",
      not tier_hits and not priced_app,
      f"тир приложения: {tier_hits}; платный заголовок: {priced_app}")

# ── FY1 (24.12.2026, дело 821, слово владельца «везде: первым 100 — год, дальше 14 дней») ─────────
# Страницы профилей, раздел для ИИ и /invest/ не называют 14 дней без бесплатного года первым 100 аккаунтам.
fy_bad = [f for f in ("chartering/index.html", "crewing/index.html", "for-ai-assistants/index.html", "llms.txt",
                      "llms-full.txt", "invest/index.html", "ai/index.html")
          if "14-day trial" in read(f) and "first 100" not in read(f)
          or re.search(r"(Start with|Starts with|after) a 14-day trial", read(f))]
check("FY1 бесплатный год первым 100 аккаунтам назван везде, где назван 14-дневный срок (кроме юридических страниц)",
      not fy_bad, f"только 14 дней: {fy_bad}")

# ── PAY20 (06.09): триал не обещает списания по окончании ─────────
# terms §13 обещал «If the trial is not cancelled before it ends, the paid
# subscription begins and the first payment is taken», тогда как в каталоге
# Paddle лежат три ПРОСТЫЕ recurring-подписки без триала: карты у продавца
# в момент триала нет, списать физически нечего. /pricing/ и /refunds/ при
# этом говорили обратное — два взаимоисключающих обещания на одном сайте,
# и худшее стояло в юридическом документе (андеррайтинг Paddle + UK-правила
# автопродления + прямой вред покупателю). Проверка: рядом со словом
# «trial» (окно ±240 символов видимого текста) не должно быть обещания
# списания. Денилист ЛИТЕРАЛЬНЫЙ: «you are not charged» и «you are never
# charged» подстроку «you are charged» не содержат и проверку проходят.
CHARGE_NEAR_TRIAL = ("payment is taken", "first payment", "will be charged",
                     "you are charged", "we charge you", "card is charged",
                     "converts to a paid", "automatically converts",
                     "not cancelled before it ends",
                     "not cancelled before the end",
                     "unless you cancel before")
trial_bad = {}
for f in HTML_FILES:
    low = re.sub(r"\s+", " ", strip_text(read(f))).lower()
    for m in re.finditer(r"\btrials?\b", low):
        win = low[max(0, m.start() - 240):m.end() + 240]
        hits = [b for b in CHARGE_NEAR_TRIAL if b in win]
        if hits:
            trial_bad.setdefault(f, set()).update(hits)
trial_bad = {f: sorted(h) for f, h in trial_bad.items()}
check("PAY20 ни одна страница не обещает списание по окончании триала "
      f"(окно ±240 симв. вокруг «trial», денилист {CHARGE_NEAR_TRIAL}): "
      "триал даёт Skipi при регистрации, платная подписка начинается "
      "только с покупкой",
      not trial_bad, f"обещает списание: {trial_bad}")

# ── Группа DL: страница загрузок англоязычная (owner 03.09) ────────
# /downloads была последней русской страницей сайта; переведена целиком
# (видимый текст, заголовки, мета, подписи кнопок, тексты писем-заявок).
# Ссылки, версии и пути к артефактам при переводе не менялись.
dl = read("downloads/index.html")
check("DL1 downloads/index.html: англоязычная страница "
      "(lang=\"en\", английский <title>, ноль кириллицы)",
      bool(dl)
      and '<html lang="en">' in dl
      and "<title>Download Skipi</title>" in dl
      and not any(ord(ch) in CYRILLIC for ch in dl))

check("DL2 downloads: ссылки на артефакты релизов живы "
      "(github releases + Google Play + App Store)",
      bool(dl)
      and dl.count("https://github.com/CaptTymur/") >= 6  # one Skipi app: 6 desktop files (On Board снят, owner 08.12.2026, дело 612)
      and "https://play.google.com/store/apps/details?id=app.skipi.seafarer" in dl
      and APPSTORE_URL in dl)

# DL4 (owner 09.09): App Store-ссылка живёт РОВНО у Seafarer и РОВНО на
# платформе ios — `products.seafarer.mobile.ios.storeUrl`. Сторож scoped:
# сначала блок `seafarer: {` … `crewing: {` (следующий продукт), внутри него
# под-блок `ios: { … }` без вложенных скобок, и уже в нём точный
# `storeUrl: "APPSTORE_URL"`. Поиск по всему файлу или lazy-regex по всему
# блоку пропустил бы мутации «ссылка уехала в crewing» и «android↔ios
# поменяли местами». Вторая половина — кнопка шаблона.
_sf_start = dl.find("seafarer: {")
_sf_end = dl.find("const channelLabels", _sf_start + 1) if _sf_start >= 0 else -1
seafarer_block = dl[_sf_start:_sf_end] if 0 <= _sf_start < _sf_end else ""
ios_block = re.search(r"\bios:\s*\{[^}]*\}", seafarer_block)
check("DL4 downloads: App Store у Seafarer/ios — в блоке seafarer под-блок "
      "ios: { … } содержит storeUrl: \"APPSTORE_URL\", и в шаблоне есть "
      "кнопка «Download on the App Store»",
      bool(ios_block)
      and f'storeUrl: "{APPSTORE_URL}"' in ios_block.group(0)
      and "Download on the App Store" in dl,
      f"seafarer-блок {'найден' if seafarer_block else 'НЕ найден'}, "
      f"ios-под-блок {'найден' if ios_block else 'НЕ найден'}, "
      f"кнопка {'есть' if 'Download on the App Store' in dl else 'нет'}")

# DL5 (owner 08.12.2026, дело 612): продукт один — приложение Skipi (канон п.1).
# Сентябрьский Skipi On Board со страницы загрузок снят: ни продукта, ни ссылок.
check("DL5 downloads: только приложение Skipi — On Board и skipi-onboard не предлагаются",
      bool(dl) and "onboard" not in dl.lower() and "on board" not in dl.lower())

dl_stub = read("download.html")
check("DL6 downloads: рядом с Desktop и Mobile есть вход в веб-версию (дело 717, 11.12.2026)",
      'data-channel="web" href="https://account.skipi.app/"' in dl and "Open Skipi web" in dl
      and "Skipi also works in the browser." in dl)
check("DL3 download.html: англоязычная заглушка-переход на /downloads "
      "(meta refresh + canonical + видимая ссылка, lang=\"en\")",
      bool(dl_stub)
      and '<html lang="en">' in dl_stub
      and 'content="0; url=/downloads"' in dl_stub
      and f'<link rel="canonical" href="{SITE}/downloads">' in dl_stub
      and '<a href="/downloads">' in dl_stub
      and not any(ord(ch) in CYRILLIC for ch in dl_stub))


# ── Группа DA: страница удаления аккаунта (07.09) ─────────────────
# Google Play (support.google.com/googleplay/android-developer/answer/13327111)
# требует в декларации Data safety веб-URL, где пользователь может запросить
# удаление аккаунта, и чтобы путь был «prominently featured and easily
# discoverable» и называл приложение так, как оно называется в сторе.
# Apple 5.1.1(v) требует того же изнутри приложения — путь в 0.4.190:
# Settings → «Skipi account» → «Delete account…».
# Главный инвариант группы — DA5: страница НЕ обещает удаление «везде».
# Журналы мозга ассистента на проде удаление аккаунта не затрагивает
# (skipi-ops RISKS №232b, открыт), поэтому обещание тотальности здесь —
# не стилистика, а неправда в документе, который читает регулятор стора.
DEL_PAGE = "delete-account/index.html"
DEL_URL = "/delete-account/"
delp = read(DEL_PAGE)
delp_head = delp.split(">", 2)[1] + ">" if delp else ""
delp_text = re.sub(r"\s+", " ", strip_text(delp))

check(f"DA1 {DEL_PAGE}: содержательная страница на {DEL_URL} "
      f"(lang=\"en\", <title>, canonical/og:url/hreflang → {DEL_URL}, "
      "не заглушка-редирект)",
      bool(delp)
      and 'lang="en"' in delp_head
      and re.search(r"<title>[^<]{5,}</title>", delp) is not None
      and canonical_of(delp) == f"{SITE}{DEL_URL}"
      and og_url_of(delp) == f"{SITE}{DEL_URL}"
      and hreflangs_of(delp) == {"en": f"{SITE}{DEL_URL}",
                                 "x-default": f"{SITE}{DEL_URL}"}
      and 'http-equiv="refresh"' not in delp,
      f"canonical={canonical_of(delp)} og:url={og_url_of(delp)} "
      f"hreflang={hreflangs_of(delp)}")

# DA2: Google требует назвать приложение ИМЕНЕМ ИЗ ЛИСТИНГА. С 12.2026 оно
# одно — «Skipi» (дело № 229): проверяем по ВИДИМОМУ тексту (в <meta> имя
# ревьюер не увидит), что приложение названо «Skipi» и что старых названий
# отдельных продуктов на странице нет нигде, включая <meta>.
DEL_OLD_NAMES = ("Skipi Seafarer", "Skipi Assistant", "Skipi Crewing",
                 "Skipi Broker")
old_names_left = [n for n in DEL_OLD_NAMES if n in delp]
check("DA2 страница удаления называет приложение именем из листинга «Skipi» "
      f"(в ВИДИМОМ тексте) и не содержит старых названий {DEL_OLD_NAMES}",
      "the Skipi app" in delp_text and "In the app Skipi" in re.sub(r"\s+", " ", delp_text)
      and not old_names_left,
      f"старые названия: {old_names_left}; видимый текст: {delp_text[:200]}")

# DA3: канал запроса = mailto с готовой темой. Отдельно href (кликабельно)
# и отдельно тема письма в видимом тексте (её человек перепишет руками,
# если почтовик не откроется).
DEL_SUBJECT = "Delete my Skipi account"
check("DA3 рабочий mailto:info@skipi.app на странице (href) и тема письма "
      f"«{DEL_SUBJECT}» в видимом тексте",
      'href="mailto:info@skipi.app' in delp and DEL_SUBJECT in delp_text,
      f"mailto-href={'есть' if 'href=\"mailto:info@skipi.app' in delp else 'нет'}; "
      f"тема={'есть' if DEL_SUBJECT in delp_text else 'нет'}")

# DA4: путь внутри приложения — ТОЧНЫЙ, как он записан в заметках ревьюеру
# ASC (skipi-ops DECISIONS 2026-09-07 (372)) и как он выглядит в 0.4.190.
# Сверка по видимому тексту со схлопнутыми пробелами: &rarr;/&ldquo;/&hellip;
# в strip_text становятся пробелами, поэтому пин — три метки подряд.
DEL_PATH_RE = re.compile(r"Settings\s+Skipi account\s+Delete account", re.I)
check("DA4 путь удаления В ПРИЛОЖЕНИИ указан точно: «Settings → Skipi "
      "account → Delete account…» (видимый текст, метки подряд)",
      bool(DEL_PATH_RE.search(delp_text)),
      f"видимый текст: {delp_text[:200]}")

# DA5 — ОТРИЦАТЕЛЬНЫЙ ЧЕК, главный в группе. Обещание тотальности запрещено
# на ЛЮБОЙ странице, которая говорит про удаление аккаунта; множество таких
# страниц ВЫВОДИТСЯ из rglob (урок G6: жёсткий кортеж молчит о новой
# странице), а не перечисляется. Смотрим ПОЛНЫЙ html: meta/og проходят мимо
# strip_text, а обещание в description видно в выдаче.
TOTALITY_BANNED = ("completely", "permanently", "forever", "everywhere",
                   "all systems", "all our systems", "every system",
                   "all copies", "without a trace", "no trace",
                   "erased from all", "wiped from",
                   # 07.09: дрилл M17 показал побег — та же ложь, собранная
                   # синонимами, ни одного слова из списка выше. Добавлены
                   # ровно продемонстрированные идиомы; проверено, что ни одна
                   # из 26 страниц сайта их сегодня не содержит.
                   "not a single byte", "anywhere on our",
                   "any place we operate", "nothing of yours",
                   "nothing is left", "nothing remains", "no copies",
                   "leaves nothing", "for good",
                   "полностью", "навсегда", "без следа")
DELETE_PAGES = [f for f in HTML_FILES
                if re.search(r"delete\w*\W{1,40}account|account\W{1,40}delet",
                             re.sub(r"\s+", " ", strip_text(read(f))), re.I)]
totality_hits = {}
for f in DELETE_PAGES:
    low = read(f).lower()
    hits = [w for w in TOTALITY_BANNED if w in low]
    if hits:
        totality_hits[f] = hits
check("DA5 ни одна страница про удаление аккаунта не обещает удаление "
      f"«везде» (денилист {TOTALITY_BANNED}; страницы выведены из rglob: "
      f"{DELETE_PAGES}): журналы мозга ассистента удаление НЕ затрагивает "
      "(RISKS №232b)",
      bool(DELETE_PAGES) and not totality_hits, f"обещает: {totality_hits}")

# DA6: адрес в sitemap.xml — Google находит страницу не только по ссылке
# из Play Console. (G6a держит то же для всех содержательных страниц;
# здесь — именной пин, чтобы удаление строки читалось как «сломали
# удаление аккаунта», а не как «сломали общий инвариант».)
check(f"DA6 sitemap.xml содержит {SITE}{DEL_URL}",
      f"<loc>{SITE}{DEL_URL}</loc>" in sitemap)

# DA7: якорная ссылка из §12 privacy — дословное требование Google для
# случая, когда путь удаления объясняется в политике: «the data deletion
# section should be highlighted and reasonably prominent (for example,
# through an anchor link)». Пин — именно §12, а не «где-нибудь в файле».
privacy_html = read("privacy.html")
m12 = re.search(r"<h2>12\..*?(?=<h2>13\.)", privacy_html, flags=re.S)
sec12 = m12.group(0) if m12 else ""
check("DA7 privacy.html §12: якорная ссылка на страницу удаления "
      f"(href=\"{DEL_URL}\" внутри секции «Your Choices and Rights»)",
      bool(sec12) and f'href="{DEL_URL}"' in sec12,
      "секция 12 не найдена" if not sec12 else "ссылки в §12 нет")

# DA8: честность — положительная половина DA5. Страница обязана НАЗВАТЬ то,
# что переживает удаление: платёжные записи (GDPR 17(3)(b), обезличиваются)
# и служебные журналы сервиса (RISKS №232b). Без этого блока страница
# формально «не врёт», но умалчивает — а именно умолчание и разбирают
# в споре с пользователем.
DEL_KEPT_MUST = ("What is kept", "Payment records", "Working logs")
kept_missing = [t for t in DEL_KEPT_MUST if t not in delp_text]
check("DA8 страница честно перечисляет, что ОСТАЁТСЯ после удаления: "
      f"{DEL_KEPT_MUST} (платёжные записи — GDPR 17(3)(b); служебные "
      "журналы — RISKS №232b)",
      not kept_missing, f"нет в видимом тексте: {kept_missing}")

# DA9: страница статическая — ни JS, ни форм, ни сторонних ресурсов
# (карточка 07.09: «без JS, без форм с отправкой, без сторонних скриптов»).
del_ext = external_hosts(delp) - ALLOWED_HOSTS
check("DA9 страница удаления статическая: нет <script>, нет <form>, "
      "нет внешних хостов сверх разрешённых",
      bool(delp) and "<script" not in delp.lower()
      and "<form" not in delp.lower() and not del_ext,
      f"внешние хосты: {del_ext}")

# DA10 (07.09) — СРОКИ ХРАНЕНИЯ. Форма Data safety, в которую менеджер
# вписывает этот URL, дословно требует, чтобы по ссылке содержалась
# информация «о том, данные каких типов будут удалены или сохранены, И О
# СРОКАХ ХРАНЕНИЯ». Без срока у сохраняемой категории ссылка не выполняет
# требование, под которое её вписывают, — то есть это блокер декларации,
# а не стилистика. Проверка не читает сам срок (число или критерий —
# решение автора), она держит СТРУКТУРУ: у каждого пункта «что остаётся»
# есть явная строка «How long:». Счёт по верхнеуровневым <li><strong> —
# вложенные подпункты попадают в кусок своего родителя, поэтому пункт,
# у которого срок стоит только в подпункте, всё равно засчитывается.
m_kept = re.search(r"<h2>What is kept, and why</h2>(.*?)<h2>", delp, flags=re.S)
kept_block = m_kept.group(1) if m_kept else ""
kept_chunks = kept_block.split("<li><strong>")[1:]
kept_no_term = [re.sub(r"\s+", " ", strip_text(c.split("</strong>")[0]))[:40]
                for c in kept_chunks if "How long:" not in c]
check("DA10 у КАЖДОЙ сохраняемой категории на странице удаления назван срок "
      "хранения или критерий («How long:») — дословное требование формы "
      f"Data safety (пунктов «что остаётся»: {len(kept_chunks)})",
      bool(kept_block) and len(kept_chunks) >= 5 and not kept_no_term,
      f"без срока: {kept_no_term}" if kept_block else "раздел «What is kept» не найден")

# DA11 (07.09) — ДВЕ НЕПРАВДЫ, снятые по аудиту 07.09
# (skipi-supervisor/audits/AUDIT-2026-09-07-play-datasafety-account-declaration.md).
# Обе были правдоподобны и обе опровергаются кодом, поэтому держим их
# исправленное состояние пином, а не памятью:
#  (а) «Anything already delivered … is in their hands» перекладывало на
#      получателя то, что физически лежит у НАС: crewing_bundles/<uid> ключуется
#      ИЗВЛЕКАТЕЛЕМ, и распакованный плейнтекстовый CV моряка остаётся на нашем
#      сервере под каталогом агентства (webapp/crewing_inbox.delete_user_bundles,
#      skipi-ops DECISIONS (383), RISKS №233b);
#  (б) «переписки удаляются» в одном разделе против «журналы ассистента не
#      затрагиваются» в другом читалось как два взаимоисключающих утверждения;
#      правда — ВТОРАЯ КОПИЯ тех же вопросов и ответов в журналах (RISKS №232b).
# Каждая половина ищется В СВОЁМ разделе, а не «где-нибудь на странице»:
# первая редакция искала «on our server» по всей странице и ловила его на
# соседней фразе списка «что удаляется» («files kept for your account on our
# serverS») — то есть мутация, вернувшая ложь «в его руках», оставляла чек
# зелёным. Проверка, которую нельзя провалить мутацией, ничего не проверяет.
m_del = re.search(r"<h2>What is deleted</h2>(.*?)<h2>", delp, flags=re.S)
deleted_block = re.sub(r"\s+", " ", strip_text(m_del.group(1) if m_del else ""))
kept_flat = re.sub(r"\s+", " ", strip_text(kept_block))
honesty_missing = []
if not re.search(r"working folder on our server", kept_flat, re.I):
    honesty_missing.append(
        "(а) в разделе «что остаётся» не сказано, что распакованная копия "
        "лежит в рабочем каталоге получателя НА НАШЕМ СЕРВЕРЕ")
if not re.search(r"second copy", deleted_block, re.I):
    honesty_missing.append(
        "(б) в разделе «что удаляется» не сказано, что у вопросов и ответов "
        "есть ВТОРАЯ КОПИЯ в журналах сервиса")
check("DA11 обе неправды, снятые аудитом 07.09, не вернулись: страница "
      "говорит, что копия отправленного остаётся НА НАШЕМ СЕРВЕРЕ у "
      "получателя, и что вопросы/ответы имеют ВТОРУЮ КОПИЮ в журналах "
      "сервиса (RISKS №232b, №233b)",
      not honesty_missing, "; ".join(honesty_missing))

# DA12 (07.09) — ОТРИЦАТЕЛЬНАЯ половина DA11, заведена по мутации менеджера
# на приёмке. DA11 держит, что правда ПРИСУТСТВУЕТ, и этого мало: менеджер
# заменил предложение «That folder is keyed to their account, not to yours»
# на старую ложь «Anything already delivered to someone else is in their
# hands, and we cannot recall it» — и сьют остался ЗЕЛЁНЫМ, потому что
# правда уцелела в соседних предложениях того же абзаца. Для комплайанс-
# документа это ХУЖЕ отсутствия проверки: страница утверждает одновременно
# и то и другое, и регулятор читает противоречие в одном абзаце.
# Отсюда пара, как у DA8/DA5: положительная половина (правда есть) + эта
# (лжи нет). Ловится КЛАСС утверждения «отправленное только у получателя,
# мы до него не дотянемся» несколькими формулировками, а не одной строкой.
# Опровергается кодом: crewing_bundles/<uid> ключуется ИЗВЛЕКАТЕЛЕМ, и
# распакованный плейнтекстовый CV лежит на НАШЕМ сервере
# (webapp/crewing_inbox.delete_user_bundles, DECISIONS (383), RISKS №233b).
# Границы списка: «not on our servers» намеренно НЕ включён — эта строка
# живо стоит в разделе «Documents on your device» («those files are not on
# our servers unless you send them somewhere») и там она ПРАВДА про
# локальный сейф. Проверено, что остальные 20 строк не встречаются ни на
# одной из html-страниц сайта.
DELIVERED_LIE = ("in their hands", "in his hands",
                 "cannot recall", "can not recall", "can't recall",
                 "out of our reach", "beyond our reach",
                 "no longer on our server", "off our servers",
                 "only with the recipient", "solely with the recipient",
                 "entirely with the recipient", "the recipient alone",
                 "we keep no copy", "keep no copy", "no copy of it",
                 "we hold no copy", "cannot take it back",
                 "gone from our side", "no access to it")
delivered_hits = {}
for f in DELETE_PAGES:
    low = read(f).lower()
    hits = [w for w in DELIVERED_LIE if w in low]
    if hits:
        delivered_hits[f] = hits
check("DA12 ни одна страница про удаление аккаунта не утверждает, что "
      "отправленное лежит ТОЛЬКО у получателя и мы до него не дотянемся "
      f"(денилист {len(DELIVERED_LIE)} формулировок; страницы выведены из "
      f"rglob: {DELETE_PAGES}): распакованный плейнтекстовый CV остаётся на "
      "НАШЕМ сервере в каталоге агентства (RISKS №233b)",
      bool(DELETE_PAGES) and not delivered_hits, f"утверждает: {delivered_hits}")


# ── Группа G: щели сьюта, вскрытые мутациями (BACKLOG №200; аудиты 05.09) ─
# Каждая проверка заведена под одну конкретную мутацию, на которой сьют
# оставался зелёным (M36, M37, M38, M40, M29, M41a/M41b, M42). Критерий
# узости — «ровно одна красная»: названная мутация красит только свою
# проверку, не соседнюю.

# G1 (M36): обратное к PAY9 состояние было запинено только для /invest/ —
# noindex,nofollow на витрине прошёл бы молча.
def robots_of(html: str) -> str:
    m = re.search(r'<meta\b[^>]*\bname="robots"[^>]*>', html, flags=re.I)
    c = re.search(r'\bcontent="([^"]*)"', m.group(0), flags=re.I) if m else None
    return c.group(1).replace(" ", "").lower() if c else ""


robots_bad = {p: robots_of(read(p)) for p in PAY_PAGES}
robots_bad = {p: v for p, v in robots_bad.items()
              if "noindex" in v or "nofollow" in v}
check("G1 /pricing/ и /refunds/ индексируемы: <meta robots> отсутствует "
      "или без noindex/nofollow", not robots_bad, f"факт: {robots_bad}")

# G2 (M37): strip_text читает DOM, а не рендер — <body style="display:none">
# оставлял PAY2/PAY3 зелёными. Это ДЕНИЛИСТ известных способов спрятать
# страницу целиком, а НЕ доказательство видимости: смотрим только
# открывающие теги <body>/<main> и наличие <template> на PAY_PAGES.
HIDE_DENYLIST = ("display:none", "visibility:hidden", "height:0", "opacity:0")


def hidden_by(html: str) -> list:
    hits = []
    for tag in re.findall(r"<(?:body|main)\b[^>]*>", html, flags=re.I):
        flat = re.sub(r"\s+", "", tag).lower()   # 'display: none' → 'display:none'
        hits += [t for t in HIDE_DENYLIST
                 if re.search(re.escape(t) + r"(?![.\d])", flat)]  # opacity:0.9 — не 0
        if re.search(r"\shidden(?=[\s>/=])", tag, flags=re.I):     # атрибут, не класс
            hits.append("hidden")
    if re.search(r"<template\b", html, flags=re.I):
        hits.append("<template>")
    return hits


hide_hits = {p: hidden_by(read(p)) for p in PAY_PAGES}
hide_hits = {p: h for p, h in hide_hits.items() if h}
check("G2 /pricing/ и /refunds/ не спрятаны целиком — ДЕНИЛИСТ на "
      "<body>/<main>: display:none, visibility:hidden, height:0, opacity:0, "
      "атрибут hidden, <template> (денилист, не доказательство видимости)",
      not hide_hits, f"факт: {hide_hits}")

# G3 (M38): нижнего порога содержательности не было — <head> + строка-суп
# с ключевыми словами + юрфутер проходили PAY1+PAY2+LTD1. Порог ТОЛЬКО для
# PAY_PAGES (у входных — ВЕРХНИЙ бюджет A5). Замеры word_count всей
# страницы 05.09: /pricing/ = 423 (436 до снятия PRO), /refunds/ = 322,
# минимальный суп ≈ 30 слов; 150 — с запасом в обе стороны.
PAY_WORD_FLOOR = 150
pay_wc = {p: word_count(read(p)) for p in PAY_PAGES}
thin = {p: n for p, n in pay_wc.items() if n < PAY_WORD_FLOOR}
check(f"G3 /pricing/ и /refunds/ содержательны: ≥ {PAY_WORD_FLOOR} слов "
      f"видимого текста (факт "
      f"{' '.join(f'{PAY_PAGES[p]}={n}' for p, n in pay_wc.items())})",
      not thin, f"мало слов: {thin}")

# G4 (M40): ту же претензию — Paddle как Merchant of Record — в terms
# сторожит PAY4; абзац privacy §8 не сторожил никто.
privacy_text = strip_text(read("privacy.html"))
check("G4 privacy.html (видимый текст): Paddle назван Merchant of Record "
      "(§8; та же претензия, что PAY4 держит в terms)",
      "Paddle" in privacy_text
      and "merchant of record" in privacy_text.lower())

# G5 (M29): PAY10 привязан к двум документам — «Russia» на /for-companies/
# прошла бы. Тот же COUNTRY_LIST, но по всему сайту, как PAY7.
country_hits_all = {}
for f in HTML_FILES:
    found = [c for c in COUNTRY_LIST if c in read(f)]
    if found:
        country_hits_all[f] = found
check(f"G5 ни один html сайта не называет страны {COUNTRY_LIST} "
      "(глобально по rglob, как PAY7; PAY10 держит только terms/privacy)",
      not country_hits_all, f"найдено: {country_hits_all}")

# G6 (M41a/M41b): LTD_PAGES, PAY_PAGES, REDIRECTS — жёсткие кортежи; новая
# англоязычная страница выходила без юрблока, без canonical и вне sitemap
# молча. Множество содержательных страниц ВЫВОДИТСЯ из rglob минус явные
# исключения, а не перечисляется: REDIRECTS (заглушки), download.html
# (заглушка DL3) и google0dd040fd25f43a16.html (подтверждение Search
# Console — удалять нельзя; canonical и юрблока не несёт).
# G6a — canonical (ПРИСУТСТВИЕ, не равенство своему URL: зеркала /en/* по
# L4/L5 указывают на корень) + адрес в sitemap.xml (исключение — явный
# список, не robots: /invest/ по PAY9). og:url и hreflang НЕ требуются —
# их нет у части легитимных страниц.
# G6b — юрблок: цикл LTD1 ниже обходит CONTENT_PAGES сверх именованного
# LTD_PAGES (отдельной строки нет намеренно — она дублировала бы LTD1).
# ENTRY_REDIRECTS (owner 28.11.2026): короткие адреса входа skipi.app/login и
# skipi.app/account — заглушки, ведущие на account.skipi.app.
ENTRY_REDIRECTS = {
    "login/index.html": "https://account.skipi.app/",
    "account/index.html": "https://account.skipi.app/app/account",
}
for page, target in ENTRY_REDIRECTS.items():
    html = read(page)
    check(f"R3 {page}: meta-refresh + видимая ссылка → {target}, noindex",
          bool(html) and f'content="0; url={target}"' in html
          and f'href="{target}"' in html and 'content="noindex"' in html)
# R5 (owner 28.11.2026, дело № 298): страница-презентация типа профиля
# кончается «создать профиль» (регистрация с этим типом) и «войти».
for slug in ("seafarer", "crewing", "chartering"):
    html = read(f"{slug}/index.html")
    finale = html.split('id="start"', 1)[1] if 'id="start"' in html else ""
    check(f"R5 {slug}/index.html: в конце — создать профиль этого типа и войти",
          f'href="https://account.skipi.app/register?profile={slug}"' in finale
          and f'href="https://account.skipi.app/login?profile={slug}"' in finale
          and html.count(f'href="https://account.skipi.app/login?profile={slug}"') == 2
          and html.count('class="scene"') == 5)
# 18.12.2026 (дело 821, слово владельца «название — только на странице skipi.app/chartering»): пилот назван словами,
# по которым брокер узнаёт рынок, — в заголовке страницы и в первой сцене.
_ch = read("chartering/index.html")
check("BZ2 chartering/index.html: «Black Sea Freight Market» в <title>, в <h1> и слова о грузах и позициях в первой сцене",
      "<title>Black Sea Freight Market" in _ch
      and '<h1 class="reveal">Black Sea Freight Market.</h1>' in _ch
      and "Live cargo offers and open vessel positions." in _ch.split('id="cargo"', 1)[0])
# BZ1 (owner 14.12.2026, дело 782, tasks/108): со страницы «Фрахтования» — явный переход на живой «Базар» без входа.
check("BZ1 chartering/index.html: первая сцена ведёт на витрину account.skipi.app/bazar/",
      '<a class="ghost reveal" href="https://account.skipi.app/bazar/">See the live Bazar'
      in read("chartering/index.html").split('id="cargo"', 1)[0])
# JB1 (owner 14.12.2026, дело 783, tasks/112): со страницы «Крюинга» — переход на витрину вакансий без входа.
check("JB1 crewing/index.html: первая сцена ведёт на витрину вакансий account.skipi.app/jobs/",
      '<a class="ghost reveal" href="https://account.skipi.app/jobs/">See live vacancies'
      in read("crewing/index.html").split('id="vacancies"', 1)[0])
check("R4 главная: кнопка входа ведёт на account.skipi.app",
      '<a class="ghost" href="https://account.skipi.app/">Log in</a>'
      in read("index.html"))
NON_CONTENT = ("download.html", "google0dd040fd25f43a16.html",
               *ENTRY_REDIRECTS)
CONTENT_PAGES = [f for f in HTML_FILES
                 if f not in REDIRECTS and f not in NON_CONTENT]
SITEMAP_EXEMPT = ("invest/index.html",)   # /invest/ — намеренно вне sitemap


def sitemap_locs_of(rel: str) -> tuple:
    """Допустимые <loc> файла. x/index.html → /x/ И /x: sitemap держит
    /downloads без слэша, и DL3 пинит именно этот адрес."""
    if rel == "index.html":
        return (f"{SITE}/",)
    if rel.endswith("/index.html"):
        d = rel[:-len("/index.html")]
        return (f"{SITE}/{d}/", f"{SITE}/{d}")
    return (f"{SITE}/{rel}",)


no_canonical = [f for f in CONTENT_PAGES
                if not re.search(r'<link\b[^>]*\brel="canonical"', read(f))]
not_in_sitemap = [f for f in CONTENT_PAGES if f not in SITEMAP_EXEMPT
                  and not any(f"<loc>{u}</loc>" in sitemap
                              for u in sitemap_locs_of(f))]
check(f"G6a все {len(CONTENT_PAGES)} содержательных страниц (rglob минус "
      f"REDIRECTS и {NON_CONTENT}): есть <link rel=\"canonical\"> и адрес "
      "в sitemap.xml (кроме /invest/)",
      bool(CONTENT_PAGES) and not no_canonical and not not_in_sitemap,
      f"без canonical: {no_canonical}; нет в sitemap: {not_in_sitemap}")


# G7 (M42): соответствие sitemap ↔ файлы не проверялось ни в одну сторону —
# несуществующий URL в sitemap проходил. Каждый <loc> → существующий файл:
# «/» → index.html; «/x/» → x/index.html; «/x.html» → x.html;
# «/x» без слэша и без .html → x/index.html (так в sitemap живёт /downloads).
def file_of_loc(loc: str):
    if not loc.startswith(f"{SITE}/"):
        return None                       # чужой хост — тоже дефект
    path = loc[len(SITE):]
    if path == "/":
        return "index.html"
    if path.endswith(".html"):
        return path.lstrip("/")
    return path.strip("/") + "/index.html"


sm_locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap)
ghost = {}
for loc in sm_locs:
    rel = file_of_loc(loc)
    if rel is None or not (ROOT / rel).is_file():
        ghost[loc] = rel
check(f"G7 sitemap.xml: каждый из {len(sm_locs)} <loc> ведёт на "
      "существующий файл (/ → index.html; /x/ и /x → x/index.html; "
      "/x.html → x.html)",
      bool(sm_locs) and not ghost, f"нет файла: {ghost}")


# ── Группа LTD: корпоративный юрблок SKIPI LTD (опубликован 03.09) ─
# Обязательные по закону сведения UK-компании. Волна «только английский»
# не имеет права их повредить, поэтому инвариант зафиксирован тестом.
# Страницы-редиректы (группа R) юрблока не несут — это заглушки.
# /en/for-companies/ и /en/presentation/ ушли отсюда в REDIRECTS
# (owner 03.09, решение 2) — юрблок теперь на верхнеуровневой паре.
# 05.09: список был хардкодом из 11 страниц — новые страницы вышли бы
# без юрблока, а тест смолчал бы. Добавлены /pricing/, /refunds/ и
# ip-notice.html (юрблока не имел вовсе, контакт вёл на чужой домен).
# 05.09-II (№200, G6b): механизм починен. LTD_PAGES остаётся именованным
# МИНИМУМОМ — пином существования каждой из 14 страниц (удалённая
# страница краснеет; ip-notice.html иначе не сторожит никто), а цикл LTD1
# сверх него обходит все CONTENT_PAGES, выведенные из rglob (группа G):
# новая страница без юрблока краснеет сама, без правки списка.
LTD_PAGES = (
    "index.html", "en/index.html", "story/index.html", "en/story/index.html",
    "downloads/index.html", "support/index.html", "invest/index.html",
    "pricing/index.html", "refunds/index.html",
    "terms.html", "privacy.html", "ip-notice.html",
)
LTD_STRINGS = ("SKIPI LTD", "England and Wales", "17433479",
               "182-184 High Street North", "E6 2JA", "info@skipi.app")
for page in LTD_PAGES + tuple(p for p in CONTENT_PAGES
                              if p not in LTD_PAGES):   # G6b
    html = read(page)
    missing = [t for t in LTD_STRINGS if t not in html]
    check(f"LTD1 {page}: юрблок SKIPI LTD полный "
          f"(название, England and Wales, No. 17433479, office, контакт)",
          bool(html) and not missing, f"нет: {missing}")

for page in REDIRECTS:
    check(f"LTD2 {page}: заглушка-редирект без юрблока (ожидаемо)",
          "17433479" not in read(page))



# ── Группа PR: строка присутствия на входных страницах (owner 10.09) ──────
# «нужно показать что у приложения есть линкедин страница, и есть аппстор
# приложение и гугл андройд плей маркет аккаунт». С 11.09 обе магазинные
# ссылки ведут на витрины разработчика со всеми приложениями аккаунта, а
# не на одну карточку Seafarer. Ссылки остаются .quiet: инвариант I1
# держит .cta ровно на трёх SaaS-входах.
PRESENCE_PAGES = ("index.html", "en/index.html")

for page in PRESENCE_PAGES:
    html = read(page)
    line = re.search(r'<p class="fork-lead presence">(.*?)</p>', html, re.S)
    check(f"PR1 {page}: строка присутствия есть и стоит в <main>",
          bool(line) and bool(line.group(1)) and line.group(1) in main_of(html),
          "нет <p class=\"fork-lead presence\"> внутри <main>")
    inner = line.group(1) if line else ""

    for name, url in (("App Store", APPSTORE_DEVELOPER_URL),
                      ("Google Play", PLAY_DEVELOPER_URL),
                      ("LinkedIn", LINKEDIN_URL)):
        a = link_to(inner, url)
        check(f"PR2 {page}: «{name}» в строке присутствия ведёт на {url}, "
              "имеет доступное имя и НЕ .cta (I1: .cta ровно на трёх SaaS-входах)",
              bool(a) and name.lower() in a["name"].lower()
              and (name == "LinkedIn" or "all apps" in a["name"].lower())
              and "cta" not in a["class"],
              f"нет ссылки на {url}, её имя не называет «{name}», или у неё .cta"
              + (f" — имя: {a['name']!r}" if a else ""))

    check(f"PR3 {page}: старой фразы-обёртки больше нет "
          "(owner просил показать места присутствия, а не предложение)",
          "is available on the" not in html,
          "в разметке осталась фраза «is available on the»")

    check(f"PR4 {page}: третье место — LinkedIn — показано",
          bool(LINKEDIN_URL) and f'href="{LINKEDIN_URL}"' in inner,
          "адрес страницы LinkedIn ещё не получен от владельца"
          if not LINKEDIN_URL else "ссылки на LinkedIn нет в строке присутствия")

# RU и EN показывают ОДИН И ТОТ ЖЕ набор мест: расхождение = разный продукт
# для разных языков.
_sets = []
for page in PRESENCE_PAGES:
    line = re.search(r'<p class="fork-lead presence">(.*?)</p>', read(page), re.S)
    _sets.append(frozenset(re.findall(r'href="([^"]+)"', line.group(1) if line else "")))
check("PR5 RU и EN показывают одинаковый набор мест присутствия",
      len(set(_sets)) == 1, f"наборы разошлись: {[sorted(x) for x in _sets]}")

# Отрицательная половина: строка присутствия ровно одна на страницу —
# дубль означал бы, что блок вставлен дважды.
for page in PRESENCE_PAGES:
    check(f"PR6 {page}: строка присутствия ровно одна",
          read(page).count('class="fork-lead presence"') == 1)

# Счёт снимается РОВНО здесь. Ошибка 10.09: подсчёт стоял на 400 строк выше,
# и всё, что дописывали ниже, не попадало ни в счёт, ни в код возврата —
# суита печатала «158/158 passed» при двух красных и выходила с нулём.
# SI1 (case 397): a signed-in visitor gets no "Log in" — the site asks the account server and
# shows who is signed in plus the two ways in (Skipi web, desktop app).
_si_js = read("assets/signed-in.js")
check("SI1 вошедшему не предлагают Log in: скрипт на главной и трёх страницах профилей",
      all('<script src="/assets/signed-in.js" defer></script>' in read(f)
          for f in ("index.html", "seafarer/index.html", "crewing/index.html", "chartering/index.html"))
      and 'ACCOUNT + "/api/site/session", { credentials: "include" }' in _si_js
      and '"Open Skipi web"' in _si_js and '"/downloads", "Desktop app"' in _si_js
      and "innerHTML" not in _si_js
      and ".signed-in-gone { display: none !important; }" in read("assets/journey.css"))

# FT1 (дело 777, 14.12.2026: на iPhone ссылки футера накладывались на «What is Skipi»): на телефоне — портрет и
# ландшафт — футер стоит обычным блоком после содержимого, не поверх экрана; на компьютере остаётся внизу экрана.
_jc = read("assets/journey.css")
check("FT1 journey.css: на узком и низком экране футер не закреплён поверх содержимого",
      "@media (max-width: 520px), (max-height: 560px) {\n    .whisper {\n        position: static;" in _jc
      and ".entry { padding-bottom: 13rem; }" not in _jc)

# HV (дело 964, владелец 22.12.2026: «мне понравилось это. давай это доработаем. но сохраним наш шрифт» → «давай это установим»):
# главная — двухколоночный макет № 3. Слева имя и строка о продукте, справа карточка «Start using Skipi as:» с подписью у каждой
# роли; на телефоне — одной колонкой: имя, карточка, разделы, значки. Разметка идёт в телефонном порядке, шапка с именем — только
# на широком экране. Шрифт Inter и цвета сайта остаются.
_HV_NOTES = (("/seafarer/", "Seafarer", "Your sea career in one place"), ("/crewing/", "Crewing", "From vacancy to a signed crew"),
             ("/chartering/", "Chartering", "Black Sea freight market"))
for _loc in ("index.html", "en/index.html"):
    _h = read(_loc); _m = main_of(_h)
    _order = [_m.find(x) for x in ('class="home-brand"', 'class="home-card', 'class="home-nav"', 'class="fork-lead presence"')]
    check(f"HV1 {_loc}: макет № 3 — шапка с именем над <main>, в <main> по порядку: имя, карточка, разделы, значки",
          '<body class="entry-page home-v3">' in _h
          and '<a class="home-logo" href="/" aria-label="Skipi home">' in _h.split("<main", 1)[0]
          and all(i >= 0 for i in _order) and _order == sorted(_order),
          f"порядок блоков в <main>: {_order}")
    check(f"HV2 {_loc}: в карточке три роли, у каждой подпись",
          all(f'<a class="cta cta-outline" href="{u}"><span class="role">{r}</span> <span class="role-note">{n}</span></a>' in _m
              for u, r, n in _HV_NOTES))
_hv = main_of(read("index.html"))
check("HV3 index.html: в карточке место для вошедшего стоит первым, строка входа — последней",
      '<div class="home-signed" data-signed-in-slot hidden></div>' in _hv
      and '<p class="home-login">Already have an account? <a class="ghost" href="https://account.skipi.app/">Log in</a></p>' in _hv
      and 0 <= _hv.find("data-signed-in-slot") < _hv.find('id="fork-lead"') < _hv.find('class="home-login"') < _hv.find('class="home-nav"'))
check("HV4 signed-in.js: на главной «Signed in as…» и «Open Skipi web» ложатся в карточку, строка «Already have an account?» уходит",
      'document.querySelector("[data-signed-in-slot]")' in _si_js and '"signed-in-card"' in _si_js and '".home-login"' in _si_js)
check("HV5 journey.css: две колонки с 900 px («brand card» / «badges card»), футер главной стоит после содержимого",
      'grid-template-areas: "brand card" "badges card";' in _jc and "@media (min-width: 900px) {" in _jc
      and ".home-v3 .whisper {\n    position: static;" in _jc)

# PC (owner 15.12.2026, дело 799): «зашёл на сайт, и ничто не привело меня к Draft Survey для компьютера. Помимо основного
# Skipi на сайте нужен каталог приложений и других продуктов, которые мы выпускаем отдельно». Путь гостя:
# главная → «Products» → Draft Survey → загрузчик своей системы или «открыть в браузере».
# С 22.12.2026 «Products» стоит в нижней строке ссылок главной (см. PJ ниже), путь тот же.
for _loc in ("index.html", "en/index.html"):
    check(f"PC1 {_loc}: на входе видна ссылка «Products» → /products/ (нижняя строка ссылок)",
          '<a class="quiet" href="/products/">Products</a>' in read(_loc).split('<footer class="whisper">', 1)[-1])
_pc = read("products/index.html") if (ROOT / "products/index.html").exists() else ""
check("PC2 /products/: каталог отдельно выпускаемых продуктов — Draft Survey ведёт на свою страницу и в браузер",
      bool(_pc) and '<link rel="canonical" href="https://skipi.app/products/">' in _pc
      and 'href="/draft-survey/"' in _pc and 'href="https://api.skipi.app/draft-survey/app/"' in _pc
      and "Skipi Draft Survey" in _pc and "<script" not in _pc.split("</head>", 1)[-1])
check("PC3 /products/: у каждого продукта названы системы, для которых он действительно выпущен",
      all(x in _pc for x in ("Windows", "macOS", "Linux", "In the browser", "iPhone and iPad", "Android"))
      and "Skipi Bunker Survey" in _pc and 'href="https://apps.apple.com/app/id6839098257"' in _pc
      and 'href="https://play.google.com/store/apps/details?id=app.skipi.bunkersurvey"' in _pc
      and "No computer version yet" in _pc)
check("PC4 /products/: основной Skipi стоит отдельно и ведёт на /downloads; страница в sitemap",
      'href="/downloads"' in _pc and "<loc>https://skipi.app/products/</loc>" in read("sitemap.xml"))
# CR (owner 18.12.2026: «зашел на страницу курсов и не вижу на продаже» / «skipi.app view courses»; ответ на странице решений —
# «отдельная страница курсов на skipi.app с ценами»): путь гостя — главная → «Courses» → /courses/ с ценами → страница курса академии.
# С 22.12.2026 «Courses» в шапке главной нет: курсы — проект Skipi Academy в списке projects.skipi.app, который ведёт на
# /courses/ (сервер аккаунтов, company_projects.HOUSE_PROJECTS); на сайте /courses/ по-прежнему открывается из каталога /products/.
# PJ (owner 22.12.2026, по снимку главной: «справа вверху должно быть what is skipi. и projects. ведь марин ресирч и сюрвееры
# это проекты»; ответы в чате: в шапке только два пункта; «Projects» ведёт на projects.skipi.app, где сверху список действующих
# проектов — Skipi Academy, сюрвейеры, Marine research; «Products» уходит в нижнюю строку, «Marine research» из неё убирается).
for _loc, _story in (("index.html", "/story/"), ("en/index.html", "/en/story/")):
    _h = read(_loc)
    _nav = _h.split('<nav class="home-nav" aria-label="Sections">', 1)[-1].split("</nav>", 1)[0]
    _links = re.findall(r'<a class="ghost" href="([^"]+)">([^<]+)</a>', _nav)
    check(f"PJ1 {_loc}: в разделах главной два пункта — «What is Skipi» и «Projects» → projects.skipi.app",
          _links == [(_story, "What is Skipi"), ("https://projects.skipi.app/", "Projects")] and _nav.count("<a ") == 2,
          f"разделы: {_links}")
    _foot = _h.split('<footer class="whisper">', 1)[-1]
    check(f"PJ2 {_loc}: в нижней строке первой стоит «Products», «Marine research» там нет (он в списке проектов)",
          _foot.split('<a class="quiet"', 2)[1].strip().startswith('href="/products/">Products</a>')
          and "Marine research" not in _foot and "/research/" not in _foot)
check("CR2 /products/: академия стоит в каталоге и ведёт на /courses/; цены — только на странице курсов",
      'id="courses"' in _pc and 'href="/courses/">Courses and prices' in _pc
      and "$" not in _pc.split('id="courses"', 1)[-1].split("</article>", 1)[0])
_cr = read("courses/index.html") if (ROOT / "courses/index.html").exists() else ""
_cr_cards = [c.split("</article>", 1)[0] for c in _cr.split('<article class="product" id="')[1:]]
check("CR3 /courses/: три курса, у каждого цена в USD и кнопка на свою страницу курса академии; страница в sitemap",
      [c.split('"', 1)[0] for c in _cr_cards] == ["captain", "captain-live", "bulker"]
      and all(re.search(r'class="course-price">\$[\d,]+<small>USD</small>', c)
              and 'href="https://academy.skipi.app/course.html?course=b1%2F' in c for c in _cr_cards)
      and '<link rel="canonical" href="https://skipi.app/courses/">' in _cr
      and "<loc>https://skipi.app/courses/</loc>" in read("sitemap.xml"))
_ds = read("draft-survey/index.html")
_ds_hero = _ds.split('<section class="hero">', 1)[-1].split("</section>", 1)[0]
check("PC5 /draft-survey/: без скрипта и для неизвестной системы — явный выбор, Windows не подставляется",
      '<a id="dl" class="cta" href="#systems" hidden>' in _ds_hero
      and '<span id="also-lead">Choose your system</span>' in _ds_hero
      and not re.search(r'<a data-os="win"[^>]*\shidden', _ds_hero)
      and all(f'data-os="{o}" data-label=' in _ds_hero for o in ("win", "mac", "linux", "ios", "android")))
check("PC6 /draft-survey/: неподписанный установщик Windows — предупреждение и веб-версия, без совета обойти защиту",
      "Run anyway" not in _ds and "not signed yet" in _ds_hero
      and 'href="https://api.skipi.app/draft-survey/app/">open it in the browser</a>' in _ds_hero)

passed = sum(1 for _, ok in results if ok)
total = len(results)
print(f"\n{passed}/{total} checks passed")
sys.exit(0 if passed == total else 1)


# DL5 (owner 30.11.2026, cases 231 / 204 / 229): one app. The separate Skipi Crewing and
# Skipi Broker builds (token sign-in, old architecture) are no longer offered for download.
check("DL5 downloads: одно приложение Skipi — отдельных сборок Crewing и Broker нет",
      bool(dl)
      and "skipi-crewing/releases" not in dl
      and "skipi-broker/releases" not in dl
      and "Skipi Crewing" not in dl and "Skipi Broker" not in dl and "Skipi Seafarer" not in dl
      and 'title: "Skipi",' in dl)
