"""Build the screen-free, speech-timed safety explainer."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "generated_assets" / "revised"
ASSETS.mkdir(parents=True, exist_ok=True)

WHITE = "#EAEAE5"
GOLD = "#EEB255"
CORAL = "#E8665A"

# Timings follow the existing transcript.json of the original recording.
# Each scene introduces a title, three different pictograms, a relation and a takeaway.
SCENES = [
    (0.0, 7.1, "ГДЕ ОРИГИНАЛЬНЫЙ ChatGPT?", ("САЙТ", "БРАУЗЕР", "АДРЕС"), ("web", "window", "check"), "ПРОВЕРЯЙТЕ АДРЕС СЕРВИСА", "flow"),
    (7.1, 12.7, "БОТ В TELEGRAM", ("TELEGRAM", "БОТ", "НЕ CHATGPT"), ("chat", "bot", "cross"), "ЭТО ДРУГОЙ СЕРВИС", "flow"),
    (12.7, 21.5, "АГРЕГАТОРЫ", ("ЗАПРОС", "ПОСРЕДНИК", "МОДЕЛЬ"), ("page", "person", "bot"), "МЕЖДУ ВАМИ И МОДЕЛЬЮ ЕСТЬ ТРЕТЬЯ СТОРОНА", "flow"),
    (21.5, 29.5, "КУДА ИДЁТ ЗАПРОС?", ("ВЫ", "ЧУЖОЙ БОТ", "ПЕРЕПИСКА"), ("person", "chat", "eye"), "СООБЩЕНИЕ ПРОХОДИТ ЧЕРЕЗ СЕРВИС", "flow"),
    (29.5, 35.7, "ДАННЫЕ ЗАПРОСОВ", ("ТЕКСТ", "ДОСТУП", "РИСК"), ("page", "eye", "warning"), "КОНФИДЕНЦИАЛЬНОСТЬ ПОД ВОПРОСОМ", "flow"),
    (35.7, 41.4, "НЕТ ГАРАНТИИ ЗАЩИТЫ", ("ЗАПРОС", "СЕРВИС", "ОБРАБОТКА"), ("chat", "window", "warning"), "РЕШАЙТЕ, КАКИЕ ДАННЫЕ МОЖНО ОТПРАВИТЬ", "flow"),
    (41.4, 49.0, "ВЫБОР ПОЛЬЗОВАТЕЛЯ", ("ОТПРАВИТЬ", "ДАТЬ ДОСТУП", "ПРИНЯТЬ РИСК"), ("page", "eye", "shield"), "ОЦЕНИТЕ УСЛОВИЯ ДО ОТПРАВКИ", "table"),
    (49.0, 53.9, "КТО ВЛАДЕЕТ БОТОМ?", ("ВЛАДЕЛЕЦ", "СЕРВИС", "ПЕРЕПИСКА"), ("person", "window", "chat"), "У ВЛАДЕЛЬЦА МОЖЕТ БЫТЬ ДОСТУП", "flow"),
    (53.9, 58.2, "ПЕРЕПИСКА В БОТЕ", ("ВАШ ТЕКСТ", "СЕРВЕР БОТА", "ЧТЕНИЕ"), ("page", "window", "eye"), "НЕ ПИШИТЕ ТУДА СЕКРЕТЫ", "flow"),
    (58.2, 62.6, "КАК ИСПОЛЬЗУЮТ ДАННЫЕ", ("ЗАПРОС", "ПРОФИЛЬ", "РЕКЛАМА"), ("chat", "person", "target"), "ДАЖЕ МАРКЕТИНГ ИСПОЛЬЗУЕТ ВАШ ТЕКСТ", "flow"),
    (62.6, 68.1, "ХУДШИЙ СЦЕНАРИЙ", ("ЗАПРОС", "ПЕРЕДАЧА", "УТЕЧКА"), ("chat", "arrow", "warning"), "ПОСЛЕ ПЕРЕДАЧИ КОНТРОЛЯ НЕТ", "flow"),
    (68.1, 76.9, "ТОКЕН В ЧАТЕ", ("КЛЮЧ", "СООБЩЕНИЕ", "БОТ"), ("key", "chat", "bot"), "НЕ ВСТАВЛЯЙТЕ КЛЮЧ В ПЕРЕПИСКУ", "flow"),
    (76.9, 83.5, "ТОКЕН ЗАСВЕЧЕН", ("ТОКЕН", "ДОСТУПЕН", "ЗАМЕНИТЬ"), ("key", "eye", "refresh"), "ПЕРЕВЫПУСТИТЕ ЕГО СРАЗУ", "flow"),
    (83.5, 91.1, "ПОМОЩНИК НАПОМИНАЕТ", ("ChatGPT", "Claude", "ЗАМЕНИ"), ("chat", "chat", "refresh"), "КОМПРОМЕТАЦИЯ ОСТАЁТСЯ РИСКОМ", "flow"),
    (91.1, 103.7, "ОТЛОЖИТЬ НЕ ПОЛУЧИТСЯ", ("СЕЙЧАС", "ПОТОМ", "СИГНАЛ"), ("clock", "clock", "warning"), "ПРОБЛЕМА ИСЧЕЗНЕТ ПОСЛЕ ЗАМЕНЫ", "flow"),
    (103.7, 110.8, "БЕЗОПАСНАЯ ПРАКТИКА", ("ФАЙЛ .env", "ОТКРЫТЬ", "ВСТАВИТЬ КЛЮЧ"), ("page", "folder", "key"), "ВПИСЫВАЙТЕ ТОКЕН ЛОКАЛЬНО", "flow"),
    (110.8, 121.3, "КАК РАБОТАЕТ .env", ("АГЕНТ СОЗДАЁТ", "ВЫ ВПИСЫВАЕТЕ", "ФАЙЛ ХРАНИТ"), ("bot", "person", "folder"), "ДОСТУП ОСТАЁТСЯ В ЛОКАЛЬНОМ ФАЙЛЕ", "table"),
    (121.3, 129.9, "РИСК ОСТАЁТСЯ ВЫБОРОМ", ("ПОКАЗАТЬ", "НЕ ПОКАЗАТЬ", "РИСК"), ("eye", "shield", "warning"), "ОБЫЧНО ЛУЧШЕ НЕ СВЕТИТЬ ТОКЕН", "flow"),
    (129.9, 139.4, "ПРОЕКТ И ПУБЛИКАЦИЯ", ("ПАПКА", "ХРАНИЛИЩЕ", "ОНЛАЙН"), ("folder", "branch", "web"), "НЕ КАЖДЫЙ ФАЙЛ ДОЛЖЕН УЛЕТЕТЬ", "flow"),
    (139.4, 148.733, "ЧТО ОСТАВИТЬ ЛОКАЛЬНО", ("ДАННЫЕ КЛИЕНТОВ", "КЛЮЧИ ДОСТУПА", "ПАРОЛИ"), ("person", "key", "shield"), "ОТДЕЛЯЙТЕ СЕКРЕТЫ ОТ ПУБЛИЧНОГО КОДА", "table"),
]

ICON = {
    "web": '<circle cx="43" cy="43" r="30"/><path d="M13 43h60M43 13c-17 16-17 44 0 60M43 13c17 16 17 44 0 60"/>',
    "window": '<rect x="11" y="18" width="64" height="51" rx="4"/><path d="M11 31h64M22 25h2M32 25h2"/>',
    "check": '<circle cx="43" cy="43" r="30"/><path d="m25 44 12 12 25-27"/>',
    "chat": '<path d="M14 18h58v45H40L24 74V63H14z"/><path d="M25 37h35M25 48h26"/>',
    "bot": '<rect x="15" y="24" width="56" height="43" rx="8"/><path d="M43 24V13M35 13h16M22 72h11M53 72h11"/><circle cx="30" cy="44" r="3"/><circle cx="56" cy="44" r="3"/>',
    "cross": '<circle cx="43" cy="43" r="30"/><path d="m30 30 26 26M56 30 30 56"/>',
    "page": '<path d="M18 12h39l13 13v48H18zM57 12v13h13M28 39h33M28 49h27M28 59h22"/>',
    "person": '<circle cx="43" cy="27" r="13"/><path d="M18 72c0-17 10-28 25-28s25 11 25 28"/>',
    "eye": '<path d="M7 44q36-35 72 0-36 35-72 0z"/><circle cx="43" cy="44" r="11"/>',
    "warning": '<path d="m43 10 36 62H7zM43 34v18M43 61v2"/>',
    "shield": '<path d="M43 10 73 21v25q0 19-30 31Q13 65 13 46V21z"/><path d="m27 44 11 10 23-24"/>',
    "target": '<circle cx="43" cy="43" r="30"/><circle cx="43" cy="43" r="18"/><circle cx="43" cy="43" r="5"/>',
    "arrow": '<path d="M13 43h58M55 27l16 16-16 16"/>',
    "key": '<circle cx="29" cy="40" r="17"/><path d="M46 40h28M61 40v14M69 40v9"/>',
    "refresh": '<path d="M68 36a27 27 0 1 0 2 21M68 36V18M68 36H50"/>',
    "clock": '<circle cx="43" cy="43" r="30"/><path d="M43 22v23l17 10"/>',
    "folder": '<path d="M11 28h24l8 9h32v34H11zM11 28v-8h25l8 8"/>',
    "branch": '<circle cx="27" cy="23" r="6"/><circle cx="27" cy="65" r="6"/><circle cx="65" cy="43" r="6"/><path d="M27 29v30M27 43h23q15 0 15 0"/>',
}

def svg(name, width, height, body):
    path = ASSETS / f"{name}.svg"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>', encoding="utf-8")
    return f"generated_assets/revised/{path.name}"

def el(name, start, end, x, y, w, h, asset, enter="fade-in"):
    return {"id": name, "start_seconds": start, "end_seconds": end,
            "purpose": name, "kind": "custom_svg", "description": name,
            "asset_path": asset,
            "placement": {"x": x/1280, "y": y/720, "width": w/1280, "height": h/720},
            "animation": {"enter": {"preset": enter, "duration_seconds": .28},
                          "exit": {"preset": "fade-out", "duration_seconds": .22}}}

def card_body(label, icon, color):
    lines = label.split(" ")
    if len(label) > 12 and len(lines) > 1:
        pivot = len(lines)//2
        display = [" ".join(lines[:pivot]), " ".join(lines[pivot:])]
    else:
        display = [label]
    texts = "".join(f'<text x="130" y="{131 + 36*i - 18*(len(display)-1)}" text-anchor="middle" fill="{WHITE}" font-family="Manrope" font-size="34" font-weight="750">{html.escape(s)}</text>' for i,s in enumerate(display))
    return (f'<rect x="2" y="2" width="256" height="158" rx="17" fill="none" stroke="{color}" stroke-width="3"/>'
            f'<g transform="translate(88 9)" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{ICON[icon]}</g>' + texts)

plan_scenes = []
for idx, (start, end, title, labels, icons, takeaway, layout) in enumerate(SCENES, 1):
    duration = end-start
    els = []
    title_asset = svg(f"{idx:02}-title", 900, 78,
        f'<text x="10" y="60" fill="{WHITE}" font-family="Manrope" font-size="48" font-weight="800">{html.escape(title)}</text>'
        f'<path d="M12 71 Q190 67 360 72" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')
    els.append(el(f"s{idx:02}-title",start,end,55,45,900,78,title_asset,"fade-in"))
    card_y = 218
    for j, (label, icon) in enumerate(zip(labels,icons)):
        color = CORAL if icon in ("warning", "cross") else (GOLD if j == 2 else WHITE)
        if layout == "table":
            row = (f'<rect x="2" y="2" width="860" height="88" rx="10" fill="none" stroke="{color}" stroke-width="3"/>'
                   f'<g transform="translate(20 6) scale(.83)" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{ICON[icon]}</g>'
                   f'<text x="140" y="58" fill="{WHITE}" font-family="Manrope" font-size="32" font-weight="750">{html.escape(label)}</text>'
                   f'<path d="M790 46h36m-12-12 12 12-12 12" fill="none" stroke="{GOLD}" stroke-width="3"/>')
            asset = svg(f"{idx:02}-card-{j}",864,92,row)
        else:
            asset = svg(f"{idx:02}-card-{j}",260,162,card_body(label,icon,color))
        arrival = start + min(duration-1.0, .8+j*.86)
        if layout == "table":
            els.append(el(f"s{idx:02}-card-{j}",arrival,end,65,160+101*j,864,92,asset))
        else:
            els.append(el(f"s{idx:02}-card-{j}",arrival,end,65+282*j,card_y,260,162,asset))
    # A relation is drawn as a separate, timed stroke rather than two floating lines.
    if layout == "flow":
        rel = svg(f"{idx:02}-relations", 890, 74,
            f'<g fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M264 38h15m-8-8 8 8-8 8M546 38h15m-8-8 8 8-8 8"/></g>')
        rel_t = start + min(duration-1.0, 2.0)
        els.append(el(f"s{idx:02}-relation",rel_t,end,65,card_y+45,890,74,rel,"fade-in"))
    words = takeaway.split()
    if len(takeaway) > 34:
        middle = len(words)//2
        note_lines = [" ".join(words[:middle]), " ".join(words[middle:])]
    else:
        note_lines = [takeaway]
    note_text = "".join(f'<text x="450" y="{55+37*k}" text-anchor="middle" fill="{GOLD}" font-family="Manrope" font-size="36" font-weight="750">{html.escape(line)}</text>' for k,line in enumerate(note_lines))
    note = svg(f"{idx:02}-note",900,110,
        f'<path d="M10 15h880" stroke="{GOLD}" stroke-width="3" fill="none"/>'
        + note_text)
    note_t = start + min(duration-1.0, 3.0)
    els.append(el(f"s{idx:02}-takeaway",note_t,end,60,460,900,110,note))
    plan_scenes.append({"id":f"s{idx:02}","start_seconds":start,"end_seconds":end,
                        "purpose":takeaway,"elements":els})

plan={"schema_version":"1.0","project":{"id":"ai-safety-revised",
    "source_video":str(ROOT/"base-no-screen.mp4"),"duration_seconds":148.733333,
    "width":1280,"height":720,"fps":30,"preserve_source_audio":True,
    "transcript":{"file":"transcript.json","origin":"existing","timing_reference":"cleaned_video"}},
    "scenes":plan_scenes}
(ROOT/"animation-plan-revised.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"{len(plan_scenes)} scenes, {sum(len(x['elements']) for x in plan_scenes)} entrances")
