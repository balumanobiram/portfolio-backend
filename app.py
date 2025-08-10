from flask import Flask, jsonify, request
from pymongo import MongoClient
from bson import ObjectId  # To handle MongoDB's ObjectId type
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# ----------------------------
# 1. Connect to MongoDB Atlas
# ----------------------------
# Replace with your own MongoDB Atlas connection string
client = MongoClient("mongodb+srv://bmanobiram:9X4lbWcoaMaXKqOc@cluster0.jchizse.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

# Select database
db = client["portfolio_db"]

# Select collection (like a table in SQL)
collection = db["credentials"]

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
def get_users():
    """
    Fetch all user documents from the database.
    Converts ObjectId to string for JSON compatibility.
    """
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    # Find the user with matching username and password
    user = collection.find_one({"username": username, "password": password})

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    print(data)
    print(user)
    return jsonify({"message":"User logged in"}), 200

# ----------------------------
# 4. READ: Get single user by ID
# ----------------------------
@app.route("/users/<id>", methods=["GET"])
def get_user(id):
    """
    Fetch a single user document by its ObjectId.
    """
    user = collection.find_one({"_id": ObjectId(id)})
    if user:
        user["_id"] = str(user["_id"])
        return jsonify(user), 200
    return jsonify({"error": "User not found"}), 404


# ----------------------------
# 5. UPDATE: Update a user by ID
# ----------------------------
@app.route("/users/<id>", methods=["PUT"])
def update_user(id):
    """
    Updates a user document by its ObjectId.
    Expects JSON: {"name": "New Name", "email": "new@example.com"}
    """
    data = request.json
    result = collection.update_one({"_id": ObjectId(id)}, {"$set": data})
    if result.matched_count:
        return jsonify({"message": "User updated"}), 200
    return jsonify({"error": "User not found"}), 404


# ----------------------------
# 6. DELETE: Delete a user by ID
# ----------------------------
@app.route("/users/<id>", methods=["DELETE"])
def delete_user(id):
    """
    Deletes a user document by its ObjectId.
    """
    result = collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count:
        return jsonify({"message": "User deleted"}), 200
    return jsonify({"error": "User not found"}), 404


# ----------------------------
# 7. Run Flask API
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)
