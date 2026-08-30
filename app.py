from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Connect to local MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["outage_tracker"]
incidents = db["incidents"]

@app.route("/")
def home():
    return jsonify({"message": "Outage Tracker API is running"})

# Helper to convert MongoDB document to JSON-friendly format
def serialize(incident):
    incident["_id"] = str(incident["_id"])
    return incident

# CREATE a new incident
@app.route("/incidents", methods=["POST"])
def create_incident():
    data = request.get_json()

    new_incident = {
        "title": data.get("title"),
        "category": data.get("category"),
        "location": data.get("location"),
        "severity": data.get("severity"),
        "status": "open",
        "notes": data.get("notes", ""),
        "created_at": datetime.utcnow().isoformat()
    }

    result = incidents.insert_one(new_incident)
    new_incident["_id"] = str(result.inserted_id)

    return jsonify(new_incident), 201

if __name__ == "__main__":
    app.run(debug=True)