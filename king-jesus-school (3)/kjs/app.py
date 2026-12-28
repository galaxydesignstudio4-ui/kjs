import os, sys, time, secrets, sqlite3, getpass
from datetime import timedelta
from functools import wraps
from flask import send_from_directory, Flask, g, render_template, request, session, redirect, url_for, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
os.makedirs(app.instance_path, exist_ok=True)
DB = os.path.join(app.instance_path, "school.db")
KEY = os.path.join(app.instance_path, "secret.key")
SQL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.sql")
if not os.path.exists(DB):
    with sqlite3.connect(DB) as c:
        with open(SQL_FILE, encoding="utf-8") as sql:
            c.executescript(sql.read())
if not os.path.exists(KEY):
    with open(KEY, "w") as f: f.write(secrets.token_hex(32))
app.config.update(SECRET_KEY=open(KEY).read(), SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("PRODUCTION") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=1), MAX_CONTENT_LENGTH=5 * 1024 * 1024)
LEVELS = ["Creche", "Nursery", "Kindergarten", "Primary 1", "Primary 2", "Primary 3",
          "Primary 4", "Primary 5", "Primary 6", "JHS 1", "JHS 2", "JHS 3"]

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g: g.db.close()

with sqlite3.connect(DB) as c:
    c.executescript("""
    CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT);
    CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY, child TEXT, dob TEXT, level TEXT,
      parent TEXT, phone TEXT, email TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, name TEXT, phone TEXT, body TEXT,
      created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS news(id INTEGER PRIMARY KEY, title TEXT, body TEXT,
      created TEXT DEFAULT CURRENT_TIMESTAMP);""")
    c.execute("INSERT INTO admins(username,password) VALUES(?,?) "
              "ON CONFLICT(username) DO UPDATE SET password=excluded.password",
              ("admin", generate_password_hash("admin")))

UP = os.path.join(app.instance_path, "uploads"); os.makedirs(UP, exist_ok=True)
# Editable text and pictures: key -> default
TEXT = dict(school="KING JESUS SCHOOL", tagline="EDUCATION, BEST INVESTMENT", logo="",
 hero_title="Raising a generation that is bright, confident and ready to lead",
 hero_text="Quality education from creche to JHS, combining strong learning, good character and technology.",
 hero_image="/static/demo/school.jpg", points="Quality curriculum\nCaring teachers\nActive clubs\nGood character",
 fac_title="Learning spaces designed for every child", fac_text="Bright classrooms, practical science, sport and reading spaces that help pupils learn with confidence.", banner_image="",
 prog_title="A balanced education, every day", prog_text="From foundational literacy to digital skills and creative expression, every programme helps pupils grow.",
 cta_title="Give your child a confident start", cta_text="Admissions are open from creche through Junior High. Visit our campus, meet our team and discover a caring community where every child is known and supported.",
 stats="Creche–JHS|Learning stages\n4|Core programmes\n1|Caring community\nAll|Pupils welcomed",
 quote="Discover the difference a caring school community can make.", quote_by="King Jesus School", about="We nurture curious, respectful learners from creche through Junior High with strong academics, good character and a joyful school community.",
 address="Your address, Accra", location_url="", phone="000 000 0000", email="info@example.com", hours="Monday to Friday, 7:00 to 15:00",
 facebook_url="", tiktok_url="", studio_url="")
KINDS = dict(facility="Facilities", program="Programmes", gallery="Gallery", news="News", about="About page", stage="Academics page")
LINK_KEYS = ("location_url", "facebook_url", "tiktok_url", "studio_url")
SEED = [("facility","Comfortable classrooms","Bright, airy rooms."),("facility","Science and computer lab","Practical lessons."),
 ("facility","Sports","Space to play and train."),("facility","Library","Books and quiet reading."),
 ("program","Academics","English, mathematics, science and more."),("program","Digital and technology","Computing skills."),
 ("program","Sports and health","Fitness and teamwork."),("program","Arts and culture","Music, dance and art."),
 ("about","Our mission","To give every child a sound education and good character."),("about","Our vision","Curious, respectful pupils ready for senior high."),
 ("stage","Creche to Kindergarten","Play, language, phonics and early numbers."),("stage","Primary 1 to 6","Core subjects, languages, computing and creative arts."),("stage","JHS 1 to 3","Core subjects and BECE preparation.")]
GALLERY_SEED = [
    ("gallery","Learning together","Pupils working and learning in a welcoming classroom.","/static/demo/class.jpg",0),
    ("gallery","Science and computing","Hands-on learning in our practical lab.","/static/demo/lab.jpg",1),
    ("gallery","Creative arts","Music, dance and art encourage imagination.","/static/demo/arts.jpg",2),
    ("gallery","Sports and health","Active play builds teamwork and confidence.","/static/demo/sport.jpg",3),
    ("gallery","Reading and discovery","A quiet place for books and learning.","/static/demo/library.jpg",4),
    ("gallery","A bright school community","A place where every child can grow.","/static/demo/school.jpg",5)]
with sqlite3.connect(DB) as c:
    c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
    new = not c.execute("SELECT 1 FROM sqlite_master WHERE name='items'").fetchone()
    c.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, kind TEXT, title TEXT, body TEXT, image TEXT DEFAULT '', date TEXT DEFAULT '', pos INTEGER DEFAULT 0)")
    if new: c.executemany("INSERT INTO items(kind,title,body) VALUES(?,?,?)", SEED)
    if not c.execute("SELECT 1 FROM items WHERE kind='gallery'").fetchone():
        c.executemany("INSERT INTO items(kind,title,body,image,pos) VALUES(?,?,?,?,?)", GALLERY_SEED)

def items(kind):
    order = "date DESC, id DESC" if kind == "news" else "pos, id"
    return db().execute(f"SELECT * FROM items WHERE kind=? ORDER BY {order}", (kind,)).fetchall()

@app.context_processor
def site():
    return dict(s={**TEXT, **dict(db().execute("SELECT key,value FROM settings").fetchall())}, items=items)

def upload_file(f):
    if not f or not f.filename: return None
    head = f.stream.read(12); f.stream.seek(0)
    ext = "jpg" if head[:3] == b"\xff\xd8\xff" else "png" if head[:8] == b"\x89PNG\r\n\x1a\n" else "webp" if head[8:] == b"WEBP" else None
    if not ext: flash("Pictures must be JPG, PNG or WEBP."); return None
    fn = secrets.token_hex(12) + "." + ext; f.save(os.path.join(UP, fn)); return fn

def upload(name):
    return upload_file(request.files.get(name))

@app.route("/uploads/<path:name>")
def uploads(name): return send_from_directory(UP, name)

def pic(value, demo):
    if value and value.startswith("/static/"): return value
    return "/uploads/" + value if value else f"/static/demo/{demo}.jpg"

def demo_for(title, kind):
    t = title.lower()
    for word, name in (("lab","lab"),("digital","lab"),("library","library"),("sport","sport"),("art","arts"),("classroom","class"),("academic","class")):
        if word in t: return name
    return "school" if kind == "news" else "class"
app.jinja_env.globals.update(pic=pic, demo_for=demo_for)

HITS = {}
def limited(kind, most, seconds=900):
    k = (kind, request.remote_addr); now = time.time()
    HITS[k] = [t for t in HITS.get(k, []) if now - t < seconds] + [now]
    return len(HITS[k]) > most

def csrf():
    session.setdefault("csrf", secrets.token_hex(16))
    return session["csrf"]
app.jinja_env.globals["csrf"] = csrf

@app.before_request
def check_csrf():
    if request.method == "POST" and not secrets.compare_digest(
            request.form.get("csrf", "").encode(), session.get("csrf", "-").encode()):
        abort(400)

@app.after_request
def headers(r):
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; frame-ancestors 'none'; form-action 'self'; base-uri 'self'")
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "same-origin"
    if request.path.startswith("/admin"): r.headers["Cache-Control"] = "no-store"
    return r

def fields(**limits):
    data = {k: request.form.get(k, "").strip() for k in limits}
    ok = all(data[k] and len(data[k]) <= n for k, n in limits.items())
    return data, ok

def save(table, data):
    cols = ",".join(data); marks = ",".join("?" * len(data))
    db().execute(f"INSERT INTO {table}({cols}) VALUES({marks})", list(data.values())); db().commit()

@app.route("/")
def home(): return render_template("home.html")

@app.route("/facilities")
def facilities(): return render_template("facilities.html")

@app.route("/about")
def about(): return render_template("about.html")

@app.route("/academics")
def academics(): return render_template("academics.html")

@app.route("/news")
def news(): return render_template("news.html")

@app.route("/gallery")
def gallery(): return render_template("gallery.html")

def public_form(template, table, limits, thanks):
    if request.method == "POST":
        data, ok = fields(**limits)
        if limited(table, 5): flash("Too many tries. Please wait 15 minutes.")
        elif not ok or (table == "applications" and data["level"] not in LEVELS):
            flash("Please fill in every field correctly.")
        else:
            save(table, data); flash(thanks); return redirect(request.path)
    return render_template(template, levels=LEVELS)

@app.route("/admissions", methods=["GET", "POST"])
def admissions():
    return public_form("admissions.html", "applications",
        dict(child=100, dob=10, level=20, parent=100, phone=20, email=120),
        "Application received. We will contact you soon.")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    return public_form("contact.html", "messages", dict(name=100, phone=20, body=1500),
        "Message sent. We will get back to you.")

def admin_only(f):
    @wraps(f)
    def inner(*a, **k):
        return f(*a, **k) if session.get("admin") else redirect(url_for("login"))
    return inner

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if limited("login", 5): flash("Too many tries. Please wait 15 minutes.")
        else:
            u = db().execute("SELECT * FROM admins WHERE username=?", (request.form.get("username", ""),)).fetchone()
            if u and check_password_hash(u["password"], request.form.get("password", "")):
                session.clear(); session.permanent = True; session["admin"] = u["id"]
                return redirect(url_for("admin"))
            flash("Wrong username or password.")
    return render_template("login.html")

@app.route("/admin")
@admin_only
def admin():
    q = lambda t: db().execute(f"SELECT * FROM {t} ORDER BY id DESC").fetchall()
    keys = [k for k in TEXT if k not in LINK_KEYS]
    return render_template("admin.html", apps=q("applications"), msgs=q("messages"), keys=keys, kinds=KINDS)

@app.post("/admin/settings")
@admin_only
def settings():
    for k in TEXT:
        is_picture = k.endswith(("image", "logo"))
        if not is_picture and k not in request.form and "remove_" + k not in request.form:
            continue
        if is_picture and k not in request.files and "remove_" + k not in request.form:
            continue
        v = upload(k) if is_picture else request.form.get(k, "")[:2000].replace("\r", "")
        if request.form.get("remove_" + k): v = ""
        if v is not None: db().execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (k, v))
    db().commit(); flash("Website updated."); return redirect(url_for("admin"))

@app.post("/admin/item")
@admin_only
def item():
    f = request.form; kind = f.get("kind")
    if kind not in KINDS or not f.get("title", "").strip(): abort(400)
    data = dict(kind=kind, title=f["title"][:150], body=f.get("body", "")[:4000], date=f.get("date", "")[:10], pos=f.get("pos", 0, type=int))
    img = upload("image")
    if img: data["image"] = img
    if f.get("id"):
        sets = ",".join(k + "=?" for k in data)
        db().execute(f"UPDATE items SET {sets} WHERE id=?", [*data.values(), f["id"]]); db().commit()
    else: save("items", data)
    flash("Saved."); return redirect(url_for("admin"))

@app.post("/admin/gallery/bulk")
@admin_only
def gallery_bulk():
    files = request.files.getlist("images")
    files = [f for f in files if f.filename]
    if not files:
        flash("Choose one or more pictures to upload.")
        return redirect(url_for("admin") + "#gallery")
    saved = 0
    pos = db().execute("SELECT COALESCE(MAX(pos), -1) + 1 FROM items WHERE kind='gallery'").fetchone()[0]
    for f in files:
        image = upload_file(f)
        if image:
            title = os.path.splitext(f.filename)[0].replace("_", " ").replace("-", " ").strip()[:150]
            db().execute("INSERT INTO items(kind,title,body,image,pos) VALUES(?,?,?,?,?)",
                         ("gallery", title or "Gallery photo", "", image, pos))
            pos += 1
            saved += 1
    db().commit()
    flash(f"{saved} gallery picture(s) uploaded.")
    return redirect(url_for("admin") + "#gallery")

@app.post("/admin/password")
@admin_only
def password():
    u = db().execute("SELECT * FROM admins WHERE id=?", (session["admin"],)).fetchone()
    new = request.form.get("new", "")
    if check_password_hash(u["password"], request.form.get("old", "")) and len(new) >= 10:
        db().execute("UPDATE admins SET password=? WHERE id=?", (generate_password_hash(new), u["id"])); db().commit(); flash("Password changed.")
    else: flash("Check your current password. The new one needs 10+ characters.")
    return redirect(url_for("admin"))

@app.post("/admin/delete/<any(applications,messages,items):table>/<int:i>")
@admin_only
def delete(table, i):
    db().execute(f"DELETE FROM {table} WHERE id=?", (i,)); db().commit(); flash("Deleted.")
    return redirect(url_for("admin"))

@app.post("/admin/logout")
def logout():
    session.clear(); return redirect(url_for("home"))

if __name__ == "__main__":
    if sys.argv[1:] == ["create-admin"]:
        user = input("Username: ").strip(); pw = getpass.getpass("Password (10+ characters): ")
        if not user or len(pw) < 10: sys.exit("Username needed and password must be 10+ characters.")
        with sqlite3.connect(DB) as c:
            c.execute("INSERT OR REPLACE INTO admins(username,password) VALUES(?,?)", (user, generate_password_hash(pw)))
        print("Admin saved.")
    else:
        app.run(port=5000)
