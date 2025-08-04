from flask import Flask, render_template, request, session, redirect, url_for
import random
import json
app = Flask(__name__)
app.secret_key = "1234abcd"
lista_wynikow = []
with open("wyniki.json", "r", encoding="UTF-8") as plik_wynikow:
    try:
        lista_wynikow = json.load(plik_wynikow)
    except Exception:
        pass
def dzialania():
    a = random.randint(0,99)
    b = random.randint(0,99)
    op = ["+", "-", "*", "/"]
    randomop = random.choice(op)
    if randomop == "+":
        odp = a + b
    elif randomop == "-":
        if b > a:
            c = a
            a = b
            b = c
        odp = a - b
    elif randomop == "*":
        while a * b > 200:
            a = random.randint(0, 99)
            b = random.randint(0, 99)
        odp = a * b
    elif randomop == "/":
        while b == 0 or a % b > 0:
            a = random.randint(0, 99)
            b = random.randint(1, 99)
        odp = a // b
    return {"a": a, "b": b, "randomop": randomop, "odp": odp}
@app.route("/", methods=["GET", "POST"])
def strona_glowna():
    if request.method == "POST":
        nick = request.form.get("nick")
        session["nick"] = nick
        session["nr"] = 0
        session["dzialania"] = [dzialania() for _ in range(6)]
        session["odpowiedzi"] = []
        session["wynik"] = 0
        return redirect(url_for("konkurs"))
    topka = sorted(lista_wynikow, key=lambda el: el["wynik"], reverse=True)
    return render_template("main.html", topka=topka)
@app.route("/konkurs", methods=["GET", "POST"])
def konkurs():
    if "nick" not in session:
        return redirect(url_for("strona_glowna"))
    if request.method == "POST":
        twoja_odp = request.form.get("odpowiedz")
        nr = session["nr"]
        dzialanie = session["dzialania"][nr]
        praw_odp = str(dzialanie["odp"]) == twoja_odp
        if praw_odp:
            session["wynik"] += 1
        session["odpowiedzi"].append({"dzialanie": f"{dzialanie['a']} {dzialanie['randomop']} {dzialanie['b']}",
                                  "twoja_odp": twoja_odp, "praw_odp": praw_odp, "wlasc_odp": dzialanie["odp"]})
    session["nr"] += 1
    if session["nr"] > 5:
        return redirect(url_for("wynik"))
    nr = session["nr"]
    dzialanie = session["dzialania"][nr]
    dzialaniex = f"{dzialanie['a']} {dzialanie['randomop']} {dzialanie['b']}"
    wynik = session["wynik"]
    return render_template("konkurs.html", dzialaniex=dzialaniex, nr=nr, wynik=wynik)
@app.route("/wynik", methods=["GET", "POST"])
def wynik():
    global lista_wynikow
    if "nick" not in session:
        return redirect(url_for("strona_glowna"))
    lista_wynikow.append({"nick": session["nick"], "wynik": session["wynik"]})
    nick = session["nick"]
    wynik = session["wynik"]
    odpow = session["odpowiedzi"]
    with open("wyniki.json", "w", encoding="UTF-8") as plik_wynikow:
        json.dump(lista_wynikow, plik_wynikow)
    session.clear()
    return render_template("wynik.html", nick=nick, wynik=wynik, odpow=odpow)
app.run(debug=True)








