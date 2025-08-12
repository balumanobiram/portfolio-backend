from flask import Flask, jsonify, request ,session
from pymongo import MongoClient
from bson import ObjectId  # To handle MongoDB's ObjectId type
from flask_cors import CORS
from flask_session import Session

app = Flask(__name__)
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.secret_key = "super-secret-key"  # replace with secure key

Session(app)

CORS(app, supports_credentials=True,origins=["http://localhost:5173"])  # <-- important

# ----------------------------
# 1. Connect to MongoDB Atlas
# ----------------------------
# Replace with your own MongoDB Atlas connection string
client = MongoClient("mongodb+srv://bmanobiram:9X4lbWcoaMaXKqOc@cluster0.jchizse.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

# Select database
db = client["portfolio_db"]

# Select collection (like a table in SQL)
collection = db["credentials"]
bankacccollection =db["bankacc"]
creditacccollection =db["creditcardacc"]
# ----------------------------
# 2. CREATE: Add a new user
# ----------------------------
@app.route("/signup", methods=["POST"])
def add_user():
    """
    Expects JSON: {"name": "John", "email": "john@example.com"}
    Inserts a new document into MongoDB and returns success message.
    """
    data = request.json  # Get JSON data from request body
    result = collection.insert_one(data)  # Insert into MongoDB
    return jsonify({"message": "User added", "id": str(result.inserted_id)}), 201


# ----------------------------
# 3. READ: Get all users
# ----------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    user = collection.find_one({"username": username, "password": password})

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    session["username"] = username
    print("from login",session)
    return jsonify({"message": "User logged in","session":session["username"]}), 200

@app.route("/check-session", methods=["GET"])
def check_session():
    print(session)
    if "username" in session:
        print("i am here")
        return jsonify({"logged_in": True, "username": session["username"]}), 200
    print("i shouldnot be here")
    return jsonify({"logged_in": False}), 200

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200

# ----------------------------
# 4. READ: Get single user by ID
# ----------------------------
@app.route("/addbank", methods=["POST"])
def addbank():
    data = request.json  # Get JSON data from request body
    result = bankacccollection.insert_one(data)  # Insert into MongoDB
    return jsonify({"message": "Bank added", "id": str(result.inserted_id)}), 200

@app.route("/addcreditcard", methods=["POST"])
def addcredit():
    data = request.json  # Get JSON data from request body
    result = creditacccollection.insert_one(data)  # Insert into MongoDB
    return jsonify({"message": "Credit card added", "id": str(result.inserted_id)}), 200

# ----------------------------
# 7. Run Flask API
# ----------------------------
if __name__ == "__main__":
    app.run(host="localhost", port=5000, debug=True)
