from flask import Flask, render_template, request, redirect, session
import sqlite3, hashlib, random, string

app = Flask(__name__)
app.secret_key = "urlsecret"

def db():
    return sqlite3.connect("database.db")

def generate_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=6))

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["username"]
        p=hashlib.sha256(request.form["password"].encode()).hexdigest()
        con=db();cur=con.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT,password TEXT)")
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        if cur.fetchone():
            session["user"]=u
            return redirect("/dashboard")
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        u=request.form["username"]
        p=hashlib.sha256(request.form["password"].encode()).hexdigest()
        con=db();cur=con.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT,password TEXT)")
        cur.execute("INSERT INTO users VALUES(?,?)",(u,p))
        con.commit()
        return redirect("/")
    return render_template("register.html")

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")
    con=db();cur=con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS urls(user TEXT, original TEXT, short TEXT, clicks INTEGER)")
    if request.method=="POST":
        url=request.form["url"]
        code=generate_code()
        cur.execute("INSERT INTO urls VALUES(?,?,?,0)",(session["user"],url,code))
        con.commit()
    cur.execute("SELECT * FROM urls WHERE user=?", (session["user"],))
    data=cur.fetchall()
    con.close()
    return render_template("dashboard.html", data=data)

@app.route("/<code>")
def redirect_url(code):
    con=db();cur=con.cursor()
    cur.execute("SELECT original FROM urls WHERE short=?", (code,))
    link=cur.fetchone()
    if link:
        cur.execute("UPDATE urls SET clicks=clicks+1 WHERE short=?", (code,))
        con.commit()
        return redirect(link[0])
    return "Invalid URL"

if __name__=="__main__":
    app.run(debug=True)
