from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import os
from dotenv import load_dotenv

# Load variables from our .env file
load_dotenv()

app = Flask(__name__)
CORS(app)

# Connect to MongoDB Atlas (cloud database) using the URI from .env
mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri)
db = client["outage_tracker"]
incidents = db["incidents"]

@app.route("/")
def home():
    return app.send_static_file("index.html")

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

# READ all incidents (with optional filters)
@app.route("/incidents", methods=["GET"])
def get_incidents():
    query = {}
    status = request.args.get("status")
    severity = request.args.get("severity")

    if status:
        query["status"] = status
    if severity:
        query["severity"] = severity

    results = list(incidents.find(query))
    results = [serialize(i) for i in results]
    return jsonify(results)

# READ one incident by ID
@app.route("/incidents/<id>", methods=["GET"])
def get_incident(id):
    incident = incidents.find_one({"_id": ObjectId(id)})
    if not incident:
        return jsonify({"error": "Incident not found"}), 404
    return jsonify(serialize(incident))

# UPDATE an incident's status
@app.route("/incidents/<id>", methods=["PUT"])
def update_incident(id):
    data = request.get_json()
    update_fields = {k: v for k, v in data.items() if k in ["status", "notes", "severity"]}

    result = incidents.update_one({"_id": ObjectId(id)}, {"$set": update_fields})
    if result.matched_count == 0:
        return jsonify({"error": "Incident not found"}), 404

    updated = incidents.find_one({"_id": ObjectId(id)})
    return jsonify(serialize(updated))

# DELETE an incident
@app.route("/incidents/<id>", methods=["DELETE"])
def delete_incident(id):
    result = incidents.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Incident not found"}), 404
    return jsonify({"message": "Incident deleted"})

if __name__ == "__main__":
    app.run(debug=True)