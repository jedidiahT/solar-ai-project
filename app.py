import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template, Response

from functions import SolarSystem, save_job, get_follow_ups, init_db, get_client_history
load_dotenv()

app = Flask(__name__)
app.json.sort_keys = False
init_db()

@app.before_request
def require_password():
    auth = request.authorization
    if not auth or auth.password != os.getenv("APP_PASSWORD"):
        return Response("Login required", 401, {"WWW-Authenticate": 'Basic realm="Solar AI"'})

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/diagnose", methods=["POST"])
def diagnose():
    data = request.json
    system = SolarSystem(
        data["client_name"],
        data["panels"],
        data["wattage"],
        data["battery_voltage"],
        data.get("system_voltage", 48),
        data.get("battery_type", "lifepo4")
        )
    result = system.to_dict()
    result["ai_diagnosis"] = system.ai_diagnose()
    save_job(system)
    return result

@app.route("/follow-ups")
def follow_ups():
    return {"follow_ups": get_follow_ups()}

@app.route("/history")
def history():
    search = request.args.get("client", "")
    return {"history": get_client_history(search)}
if __name__ == "__main__":
    debug_mode = os.getenv("DEBUG_MODE", "false") == "true"
    app.run(host='0.0.0.0', debug=debug_mode)
