from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="tris@2005",
    database="bookstore"
)

cursor = db.cursor()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "INSERT INTO users (username,password) VALUES (%s,%s)",
            (username,password)
        )
        db.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cursor.fetchone()

        if user:
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid Username or Password"

    return render_template("login.html")


@app.route("/add_to_cart/<title>/<price>")
def add_to_cart(title, price):

    if "user" not in session:
        return redirect("/login")

    username = session["user"]

    cursor.execute(
        "INSERT INTO cart (username, book_title, price) VALUES (%s,%s,%s)",
        (username, title, price)
    )

    db.commit()

    return redirect("/")


@app.route("/cart")
def cart():

    username = session["user"]

    cursor.execute("SELECT * FROM cart WHERE username=%s", (username,))
    items = cursor.fetchall()

    total = 0
    for item in items:
        total += item[3]

    return render_template("cart.html", items=items, total=total)


@app.route("/remove/<id>")
def remove(id):

    cursor.execute("DELETE FROM cart WHERE id=%s", (id,))
    db.commit()

    return redirect("/cart")


@app.route("/checkout")
def checkout():

    username = session["user"]

    cursor.execute("SELECT * FROM cart WHERE username=%s", (username,))
    items = cursor.fetchall()

    for item in items:
        cursor.execute(
            "INSERT INTO orders(username,book_title,price) VALUES(%s,%s,%s)",
            (item[1], item[2], item[3])
        )

    cursor.execute("DELETE FROM cart WHERE username=%s", (username,))
    db.commit()

    return redirect("/orders")


@app.route("/orders")
def orders():

    username = session["user"]

    cursor.execute("SELECT * FROM orders WHERE username=%s", (username,))
    items = cursor.fetchall()

    return render_template("orders.html", items=items)
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)