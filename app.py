from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ---------- HOME PAGE ----------
@app.route("/")
def home():
    return """
    <html>
        <head>
            <title>Mera Website</title>
        </head>
        <body style="font-family: Arial; text-align: center; margin-top: 50px;">
            <h1>🚀 Welcome to Mera Server!</h1>
            <p>Yeh Flask se banaya gaya basic server hai.</p>
            <p><a href="/about">About page dekhein</a></p>
        </body>
    </html>
    """

# ---------- ABOUT PAGE ----------
@app.route("/about")
def about():
    return "<h2>Yeh About page hai. Aap isse customize kar sakte hain.</h2>"

# ---------- SIMPLE API EXAMPLE ----------
@app.route("/api/hello", methods=["GET"])
def api_hello():
    name = request.args.get("name", "Dost")
    return jsonify({"message": f"Namaste, {name}!"})

# ---------- RUN SERVER ----------
if __name__ == "__main__":
    # host="0.0.0.0" -> local network ke doosre devices se bhi access ho sakega
    # debug=True -> development ke time helpful, live me False rakhein
    app.run(host="0.0.0.0", port=5000, debug=True)