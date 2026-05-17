from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(255))


class Category(db.Model):

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )


class Operation(db.Model):

    __tablename__ = "operations"

    id = db.Column(db.Integer, primary_key=True)

    date = db.Column(db.String(100))

    sum = db.Column(db.Float)

    type_operation = db.Column(db.String(50))

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id")
    )