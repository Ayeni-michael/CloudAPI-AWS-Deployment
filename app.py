
from flask import Flask, jsonify

# Create the Flask application
app = Flask(__name__)


# Home endpoint
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to CloudAPI!",
        "status": "success"
    })


# API status endpoint
@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "status": "success",
        "message": "CloudAPI is running successfully"
    })


# API information endpoint
@app.route("/api/info", methods=["GET"])
def api_info():
    return jsonify({
        "application": "CloudAPI",
        "description": "A Python Flask REST API",
        "version": "1.0.0",
        "developer": "Cloud Computing Project"
    })


# Run the application
if __name__ == "__main__":
    app.run(debug=True)
