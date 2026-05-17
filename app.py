from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Category, Operation
import requests

app = Flask(__name__)
app.config.from_pyfile("config.py")
db.init_app(app)
with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return render_template("index.html")


# РЕГИСТРАЦИЯ
@app.route("/reg", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        login = request.form["login"]

        password = request.form["password"]

        user = User.query.filter_by(name=login).first()

        if user:
            return "Пользователь уже существует"

        hash_password = generate_password_hash(password)

        new_user = User(
            name=login,
            password=hash_password
        )

        db.session.add(new_user)

        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# ВХОД
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        login = request.form["login"]

        password = request.form["password"]

        user = User.query.filter_by(name=login).first()

        if user and check_password_hash(user.password, password):

            session["user_id"] = user.id

            return redirect("/operations")

        return "Неверный логин или пароль"

    return render_template("login.html")


# ДОБАВЛЕНИЕ КАТЕГОРИИ
@app.route("/add_category", methods=["GET", "POST"])
def add_category():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        category_name = request.form["name"]

        category = Category(
            name=category_name,
            user_id=session["user_id"]
        )

        db.session.add(category)

        db.session.commit()

        return redirect("/operations")

    return render_template("add_category.html")


# ДОБАВЛЕНИЕ ОПЕРАЦИИ
@app.route("/add_operation", methods=["GET", "POST"])
def add_operation():

    if "user_id" not in session:
        return redirect("/login")

    categories = Category.query.filter_by(
        user_id=session["user_id"]
    ).all()

    if request.method == "POST":

        operation_type = request.form["type_operation"]

        amount = float(request.form["sum"])

        date = request.form["date"]

        category_id = int(request.form["category_id"])

        category = Category.query.filter_by(
            id=category_id,
            user_id=session["user_id"]
        ).first()

        if not category:
            return "Категория не найдена"

        operation = Operation(
            type_operation=operation_type,
            sum=amount,
            date=date,
            user_id=session["user_id"],
            category_id=category_id
        )

        db.session.add(operation)

        db.session.commit()

        return redirect("/operations")

    return render_template(
        "add_operation.html",
        categories=categories
    )


# ОПЕРАЦИИ
@app.route("/operations")
def operations():

    if "user_id" not in session:
        return redirect("/login")

    currency = request.args.get("currency", "RUB")

    operations = Operation.query.filter_by(
        user_id=session["user_id"]
    ).all()

    rate = 1

    if currency != "RUB":

        response = requests.get(
            f"http://127.0.0.1:5001/rate?currency={currency}"
        )

        data = response.json()

        rate = data["rate"]

    result = []

    for op in operations:

        category = Category.query.get(op.category_id)

        result.append({
            "date": op.date,
            "sum": round(op.sum / rate, 2),
            "type": op.type_operation,
            "category": category.name
        })

    return render_template(
        "operations.html",
        operations=result,
        currency=currency
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)