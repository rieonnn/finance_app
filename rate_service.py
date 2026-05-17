from flask import Flask, request, jsonify

app = Flask(__name__)

rates = {
    "USD": 90,
    "EUR": 100
}


@app.route("/rate")
def rate():

    currency = request.args.get("currency")

    if currency not in rates:

        return jsonify({
            "message": "UNKNOWN CURRENCY"
        }), 400

    return jsonify({
        "rate": rates[currency]
    })


if __name__ == "__main__":
    app.run(port=5001)