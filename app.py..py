
from flask import Flask, request, redirect, url_for, session, render_template_string
import sqlite3
import os
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get(
    "VASKICHA_SECRET_KEY",
    "change-this-secret-before-publishing"
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database.db"
ADMIN_PASSWORD = os.environ.get("VASKICHA_ADMIN_PASSWORD", "Vaskicha2026!")
CONTACT_EMAIL = "vaskoboqnov33@gmail.com"

# УСЛУГИ
SERVICES = {
    "shofyorski-uslugi": {
        "name": "Шофьорски услуги",
        "short": "Удобно и спокойно придвижване според твоите нужди.",
        "description": "Когато ти трябва удобно придвижване, VASKICHA е насреща. Свържи се с нас, опиши маршрута и предпочитаното време, а ние ще обсъдим възможностите.",
        "benefits": [
            "Уговаряне според твоя график",
            "Ясна комуникация предварително",
            "Индивидуален подход към всяка заявка"
        ],
        "image": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1400&q=85"
    },
    "pochistvane": {
        "name": "Почистване",
        "short": "Повече свежест и ред, с по-малко усилия от твоя страна.",
        "description": "Заяви почистване според това, от което имаш нужда. Опиши помещението и желаната услуга, за да уточним подробностите и възможностите.",
        "benefits": [
            "Услуга според конкретните нужди",
            "Предварително уточняване на задачите",
            "Внимание към детайлите"
        ],
        "image": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1400&q=85"
    },
    "dostavki": {
        "name": "Доставки",
        "short": "Практично решение, когато искаш да спестиш време.",
        "description": "Изпрати заявка за доставка и посочи какво трябва да бъде взето и къде да бъде доставено. Ще се свържем с теб за уточняване.",
        "benefits": [
            "Уточняване на адресите предварително",
            "Удобна заявка през сайта",
            "Информация за изпълнението"
        ],
        "image": "https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?auto=format&fit=crop&w=1400&q=85"
    },
    "fotografiya": {
        "name": "Фотография",
        "short": "Запази важните моменти в красиви кадри.",
        "description": "Разкажи ни какво искаш да заснемем – повод, събитие или лична фотосесия. Ще обсъдим идеята, стила и възможностите.",
        "benefits": [
            "Обсъждане на идея и стил",
            "Подход според повода",
            "Предварително уточняване на детайлите"
        ],
        "image": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=1400&q=85"
    },
    "drugi-uslugi": {
        "name": "Други услуги",
        "short": "Имаш друга задача? Разкажи ни и ще обсъдим как можем да помогнем.",
        "description": "Не намираш търсената услуга в списъка? Изпрати ни описание на това, от което имаш нужда. Ще разгледаме запитването и ще се свържем с теб.",
        "benefits": [
            "Можеш да опишеш различна задача",
            "Всяка заявка се разглежда индивидуално",
            "Получаваш отговор след уточняване"
        ],
        "image": "https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=1400&q=85"
    }
}

# ДИЗАЙН
STYLE = """
<style>
:root {
    --bg: #101113;
    --panel: #191b1f;
    --panel2: #202329;
    --orange: #ff8500;
    --text: #f7f7f7;
    --muted: #a9abb1;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: Arial, Helvetica, sans-serif;
    line-height: 1.6;
}
a { color: inherit; text-decoration: none; }
.wrap { width: min(1160px, 92%); margin: auto; }
nav {
    min-height: 76px;
    display: flex;
    align-items: center;
    border-bottom: 1px solid #292b30;
    background: #101113;
    position: sticky;
    top: 0;
    z-index: 5;
}
.brand { font-size: 25px; font-weight: 800; letter-spacing: 1px; }
.brand span { color: var(--orange); }
.navlinks { display: flex; gap: 26px; color: #ddd; font-size: 14px; }
.navlinks a:hover { color: var(--orange); }
.btn {
    display: inline-block;
    background: var(--orange);
    color: #111;
    padding: 14px 23px;
    font-weight: 700;
    border: 0;
    border-radius: 4px;
    cursor: pointer;
}
.btn:hover { background: #ff9d2e; }
.btn.outline {
    background: transparent;
    color: #fff;
    border: 1px solid #777;
}
.btn.outline:hover { border-color: var(--orange); color: var(--orange); }
.hero {
    min-height: 570px;
    display: flex;
    align-items: center;
    background:
        linear-gradient(90deg, rgba(0,0,0,.88), rgba(0,0,0,.48)),
        url('https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=2000&q=90') center/cover;
}
.hero-content { max-width: 760px; padding: 90px 0; }
.eyebrow {
    color: var(--orange);
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    font-size: 13px;
}
.hero h1 { font-size: clamp(38px, 6vw, 68px); line-height: 1.05; margin: 18px 0; }
.hero p { font-size: 18px; color: #d0d0d0; max-width: 650px; margin-bottom: 30px; }
section { padding: 76px 0; }
.section-head { text-align: center; max-width: 720px; margin: 0 auto 38px; }
.section-head h2 { font-size: 36px; margin: 8px 0; }
.section-head p { color: var(--muted); }
.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }
.service-card {
    background: var(--panel);
    border: 1px solid #292c31;
    border-radius: 9px;
    overflow: hidden;
    transition: .2s;
}
.service-card:hover { transform: translateY(-4px); border-color: var(--orange); }
.service-card img { width: 100%; height: 205px; object-fit: cover; display: block; }
.service-body { padding: 22px; }
.service-body h3 { margin: 0 0 8px; font-size: 21px; }
.service-body p { color: var(--muted); min-height: 52px; }
.more { color: var(--orange); font-weight: 700; }
.split { display: grid; grid-template-columns: 1fr 1fr; gap: 38px; align-items: center; }
.split img { width: 100%; height: 360px; object-fit: cover; border-radius: 10px; }
.split p, .muted { color: var(--muted); }
.checks { padding: 0; list-style: none; }
.checks li { margin: 12px 0; }
.checks li:before { content: '✓'; color: var(--orange); font-weight: bold; margin-right: 10px; }
.band {
    background: linear-gradient(120deg, #202329, #141518);
    border: 1px solid #30333a;
    border-radius: 12px;
    padding: 36px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 25px;
}
.contact-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; }
.contact-card { background: var(--panel2); padding: 26px; border-radius: 10px; }
.contact-card h3 { margin: 0 0 8px; }
.contact-card p { color: var(--muted); margin: 0; }
.contact-card a { color: var(--orange); }
form { display: grid; gap: 14px; max-width: 700px; }
label { font-weight: 700; font-size: 14px; }
input, select, textarea {
    width: 100%;
    padding: 14px;
    background: #111317;
    border: 1px solid #3b3e45;
    border-radius: 5px;
    color: #fff;
    font: inherit;
}
textarea { min-height: 130px; resize: vertical; }
.form-panel {
    background: var(--panel);
    padding: 30px;
    border: 1px solid #2c2f35;
    border-radius: 10px;
}
.page-hero { padding: 70px 0 35px; background: #17191d; }
.detail-layout { display: grid; grid-template-columns: 1.1fr .9fr; gap: 34px; align-items: start; }
.detail-layout img { width: 100%; height: 390px; object-fit: cover; border-radius: 10px; }
.detail-copy { background: var(--panel); padding: 28px; border-radius: 10px; border: 1px solid #30333a; }
footer { padding: 30px 0; border-top: 1px solid #2b2d32; color: var(--muted); font-size: 14px; }
.footer-row { display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap; }
table { width: 100%; border-collapse: collapse; background: var(--panel); }
th, td { padding: 12px; border-bottom: 1px solid #34373d; text-align: left; }
th { color: var(--orange); }
.notice { padding: 14px; background: #292016; border: 1px solid #75430e; border-radius: 6px; color: #ffd9ad; }
@media(max-width:800px) {
    .navlinks { gap: 12px; font-size: 12px; }
    .cards { grid-template-columns: 1fr 1fr; }
    .split, .detail-layout { grid-template-columns: 1fr; }
    .hero { min-height: 500px; }
    .band { display: block; }
    .band .btn { margin-top: 15px; }
}
@media(max-width:560px) {
    nav { padding: 16px 0; align-items: flex-start; }
    nav .wrap { flex-wrap: wrap; gap: 12px; }
    .navlinks { flex-wrap: wrap; justify-content: flex-end; }
    .brand { font-size: 20px; }
    .cards, .contact-grid { grid-template-columns: 1fr; }
    .hero-content { padding: 65px 0; }
    .hero p { font-size: 16px; }
    section { padding: 55px 0; }
    .section-head h2 { font-size: 29px; }
}
</style>
"""

# ОСНОВЕН HTML ШАБЛОН
BASE = """
<!doctype html>
<html lang="bg">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | VASKICHA</title>
""" + STYLE + """
</head>
<body>
<nav>
    <div class="wrap" style="display:flex;align-items:center;justify-content:space-between;width:100%">
        <a class="brand" href="/">VAS<span>KICHA</span></a>
        <div class="navlinks">
            <a href="/">Начало</a>
            <a href="/#services">Нашите услуги</a>
            <a href="/#about">За нас</a>
            <a href="/#contact">Контакти</a>
            <a href="/#request">Заяви услуга</a>
        </div>
    </div>
</nav>
{{ content|safe }}
<footer>
    <div class="wrap footer-row">
        <div>© VASKICHA — Всички права запазени.</div>
        <div>Контакт: <a href="mailto:""" + CONTACT_EMAIL + """">""" + CONTACT_EMAIL + """</a></div>
    </div>
</footer>
</body>
</html>
"""

# НАЧАЛНА СТРАНИЦА
HOME = """
<header class="hero">
    <div class="wrap">
        <div class="hero-content">
            <div class="eyebrow">Услуги с внимание към детайла</div>
            <h1>Твоето ежедневие.<br><span style="color:var(--orange)">По-лесно с VASKICHA.</span></h1>
            <p>Практични услуги, лично отношение и удобна заявка на едно място. Избери от нашите услуги и ни разкажи от какво имаш нужда.</p>
            <a class="btn" href="#services">Разгледай услугите</a>
            <a class="btn outline" href="#request">Изпрати заявка</a>
        </div>
    </div>
</header>

<section id="services">
    <div class="wrap">
        <div class="section-head">
            <div class="eyebrow">Как можем да помогнем</div>
            <h2>Нашите услуги</h2>
            <p>Избери категория, отвори подробностите и изпрати заявка.</p>
        </div>
        <div class="cards">
            {% for slug, s in services.items() %}
            <a class="service-card" href="{{ url_for('service_detail', slug=slug) }}">
                <img src="{{ s.image }}" alt="{{ s.name }}">
                <div class="service-body">
                    <h3>{{ s.name }}</h3>
                    <p>{{ s.short }}</p>
                    <span class="more">Научи повече →</span>
                </div>
            </a>
            {% endfor %}
        </div>
    </div>
</section>

<section id="about">
    <div class="wrap split">
        <img src="https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=1200&q=85" alt="Екип и обслужване">
        <div>
            <div class="eyebrow">За VASKICHA</div>
            <h2>Лесен начин да заявиш това, от което имаш нужда.</h2>
            <p>Вярваме в ясната комуникация и индивидуалния подход. Изпрати запитване през сайта, опиши задачата и ще се свържем с теб, за да уточним подробностите.</p>
            <ul class="checks">
                <li>Лесна онлайн заявка</li>
                <li>Пет категории услуги на едно място</li>
                <li>Лично уточняване на всяко запитване</li>
            </ul>
        </div>
    </div>
</section>

<section>
    <div class="wrap">
        <div class="band">
            <div>
                <div class="eyebrow">Готов ли си?</div>
                <h2 style="margin:5px 0">Нека обсъдим как можем да помогнем.</h2>
                <div class="muted">Изпрати заявка и ще се свържем с теб.</div>
            </div>
            <a class="btn" href="#request">Заяви услуга</a>
        </div>
    </div>
</section>

<section id="request">
    <div class="wrap">
        <div class="section-head">
            <div class="eyebrow">Свържи се с нас</div>
            <h2>Изпрати запитване</h2>
            <p>Попълни формата и ще получим заявката ти.</p>
        </div>
        <div class="form-panel" style="margin:auto">
            <form method="post" action="{{ url_for('new_request') }}">
                <div><label>Име</label><input name="name" required maxlength="100" placeholder="Твоето име"></div>
                <div><label>Телефон</label><input name="phone" required maxlength="40" placeholder="Телефон за връзка"></div>
                <div>
                    <label>Избери услуга</label>
                    <select name="service" required>
                        <option value="">Избери категория</option>
                        {% for slug, s in services.items() %}
                        <option value="{{ s.name }}">{{ s.name }}</option>
                        {% endfor %}
                    </select>
                </div>
                <div><label>Какво ти е необходимо?</label><textarea name="message" maxlength="2000" placeholder="Опиши накратко как можем да помогнем..."></textarea></div>
                <button class="btn" type="submit">Изпрати заявка</button>
            </form>
        </div>
    </div>
</section>

<section id="contact">
    <div class="wrap">
        <div class="section-head">
            <div class="eyebrow">Контакти</div>
            <h2>Нека поговорим</h2>
            <p>Изпрати ни имейл или заявка през формата.</p>
        </div>
        <div class="contact-grid">
            <div class="contact-card">
                <h3>Имейл</h3>
                <p>За въпроси и запитвания:</p>
                <a href="mailto:{{ email }}">{{ email }}</a>
            </div>
            <div class="contact-card">
                <h3>Онлайн заявка</h3>
                <p>Използвай формата на сайта, за да опишеш услугата, която търсиш.</p>
                <a href="#request">Към формата →</a>
            </div>
        </div>
    </div>
</section>
"""

# СТРАНИЦА ЗА УСЛУГА
DETAIL = """
<div class="page-hero">
    <div class="wrap">
        <div class="eyebrow">VASKICHA / Нашите услуги</div>
        <h1 style="font-size:42px;margin:8px 0">{{ service.name }}</h1>
        <p class="muted">{{ service.short }}</p>
    </div>
</div>
<section>
    <div class="wrap detail-layout">
        <img src="{{ service.image }}" alt="{{ service.name }}">
        <div class="detail-copy">
            <div class="eyebrow">Повече за услугата</div>
            <h2>{{ service.name }}</h2>
            <p class="muted">{{ service.description }}</p>
            <h3>Какво получаваш</h3>
            <ul class="checks">
                {% for item in service.benefits %}
                <li>{{ item }}</li>
                {% endfor %}
            </ul>
            <a class="btn" href="{{ url_for('home') }}#request">Заяви тази услуга</a>
        </div>
    </div>
</section>
"""

# СТРАНИЦА СЛЕД ИЗПРАЩАНЕ НА ЗАЯВКА
THANKS = """
<section>
    <div class="wrap" style="max-width:700px;text-align:center;padding:90px 0">
        <div class="eyebrow">VASKICHA</div>
        <h1>Благодарим ти!</h1>
        <p class="muted">Твоята заявка е получена успешно. Ще се свържем с теб за уточняване на подробностите.</p>
        <a class="btn" href="/">Обратно към началната страница</a>
    </div>
</section>
"""


# БАЗА ДАННИ
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                service TEXT NOT NULL,
                message TEXT,
                status TEXT DEFAULT 'Нова',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


# ОБЩА ФУНКЦИЯ ЗА СТРАНИЦИТЕ
def page(content, title="Начало", **context):
    rendered_content = render_template_string(content, **context)
    return render_template_string(
        BASE,
        content=rendered_content,
        title=title
    )


# НАЧАЛНА СТРАНИЦА
@app.route("/")
def home():
    return page(HOME, "Начало", services=SERVICES, email=CONTACT_EMAIL)


# ПОДРОБНОСТИ ЗА УСЛУГА
@app.route("/services/<slug>")
def service_detail(slug):
    service = SERVICES.get(slug)
    if not service:
        return redirect(url_for("home"))
    return page(DETAIL, service["name"], service=service)


# ПОЛУЧАВАНЕ НА ЗАЯВКИ
@app.route("/request", methods=["POST"])
def new_request():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()
    message = request.form.get("message", "").strip()

    valid_services = [item["name"] for item in SERVICES.values()]

    if not name or not phone or service not in valid_services:
        return "Моля, попълни име, телефон и избери валидна услуга.", 400

    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO requests (name, phone, service, message)
            VALUES (?, ?, ?, ?)
            """,
            (name, phone, service, message)
        )

    return page(THANKS, "Заявката е изпратена")


# АДМИНИСТРАТОРСКИ ВХОД
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        error = "Грешна парола. Опитай отново."
    else:
        error = ""

    content = """
    <section>
        <div class="wrap" style="max-width:440px">
            <div class="form-panel">
                <div class="eyebrow">VASKICHA ADMIN</div>
                <h1>Вход за администратор</h1>
                {% if error %}<p class="notice">{{ error }}</p>{% endif %}
                <form method="post">
                    <label>Администраторска парола</label>
                    <input type="password" name="password" required>
                    <button class="btn" type="submit">Влез</button>
                </form>
            </div>
        </div>
    </section>
    """
    return page(content, "Администратор", error=error)


# АДМИНИСТРАТОРСКИ ПАНЕЛ
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("login"))

    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM requests ORDER BY id DESC"
        ).fetchall()

    content = """
    <section>
        <div class="wrap">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap">
                <div>
                    <div class="eyebrow">VASKICHA ADMIN</div>
                    <h1>Клиентски заявки</h1>
                    <p class="muted">Общо заявки: {{ rows|length }}</p>
                </div>
                <a class="btn outline" href="{{ url_for('logout') }}">Изход</a>
            </div>

            {% if rows %}
            <div style="overflow-x:auto">
                <table>
                    <tr>
                        <th>№</th><th>Име</th><th>Телефон</th>
                        <th>Услуга</th><th>Описание</th><th>Статус</th><th>Дата</th>
                    </tr>
                    {% for r in rows %}
                    <tr>
                        <td>{{ r['id'] }}</td>
                        <td>{{ r['name'] }}</td>
                        <td>{{ r['phone'] }}</td>
                        <td>{{ r['service'] }}</td>
                        <td>{{ r['message'] }}</td>
                        <td>{{ r['status'] }}</td>
                        <td>{{ r['created_at'] }}</td>
                    </tr>
                    {% endfor %}
                </table>
            </div>
            {% else %}
            <p class="muted">Все още няма получени заявки.</p>
            {% endif %}
        </div>
    </section>
    """
    return page(content, "Клиентски заявки", rows=rows)


# ИЗХОД ОТ АДМИНИСТРАТОРСКИЯ ПАНЕЛ
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# СТАРТИРАНЕ НА САЙТА
if __name__ == "__main__":
    create_database()
    print("VASKICHA is starting...")
    print("Open http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False)
