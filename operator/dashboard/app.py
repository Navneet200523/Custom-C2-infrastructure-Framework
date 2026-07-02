from flask import Flask, render_template, request, jsonify, send_file
from flask_socketio import SocketIO
import sys, os, requests, urllib3
urllib3.disable_warnings()

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR   = os.path.join(BASE_DIR, "static")

sys.path.insert(0, os.path.join(BASE_DIR, "../.."))
from server.db.models import db, Agent, Task, FileRequest, Notification
from shared.mitre_mapper import tag_command

C2 = "https://127.0.0.1:5443"

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "../../c2.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "changeme_dashboard"
db.init_app(app)
socketio = SocketIO(app)

def c2_get(path):
    return requests.get(f"{C2}{path}", verify=False).json()

def c2_post(path, data):
    return requests.post(f"{C2}{path}", json=data, verify=False).json()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/agents")
def agents():
    return jsonify(c2_get("/agents"))

@app.route("/status/<agent_id>")
def status(agent_id):
    return jsonify(c2_get(f"/status/{agent_id}"))

@app.route("/task", methods=["POST"])
def task():
    return jsonify(c2_post("/task", request.get_json()))

@app.route("/tasks/<agent_id>")
def tasks(agent_id):
    return jsonify(c2_get(f"/tasks/{agent_id}"))

@app.route("/network_map")
def network_map():
    return jsonify(c2_get("/network_map"))

@app.route("/notifications")
def notifications():
    return jsonify(c2_get("/notifications"))

@app.route("/notifications/unseen_count")
def unseen_count():
    return jsonify(c2_get("/notifications/unseen_count"))

@app.route("/notifications/mark_seen", methods=["POST"])
def mark_seen():
    return jsonify(c2_post("/notifications/mark_seen", {}))

@app.route("/file/request", methods=["POST"])
def file_request():
    return jsonify(c2_post("/file/request", request.get_json()))

@app.route("/file/list/<agent_id>")
def file_list(agent_id):
    return jsonify(c2_get(f"/file/list/{agent_id}"))

@app.route("/file/download/<int:freq_id>")
def file_download(freq_id):
    resp = requests.get(f"{C2}/file/download/{freq_id}", verify=False, stream=True)
    if resp.status_code != 200:
        return jsonify({"error": "File not ready"}), 404
    from flask import Response
    return Response(
        resp.content,
        headers={
            "Content-Disposition": resp.headers.get("Content-Disposition", "attachment"),
            "Content-Type":        resp.headers.get("Content-Type", "application/octet-stream")
        }
    )

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    print(f"[*] Template dir : {TEMPLATE_DIR}")
    print(f"[*] Static dir   : {STATIC_DIR}")
    print("[*] Dashboard at http://127.0.0.1:8080")
    socketio.run(app, host="0.0.0.0", port=8080, debug=True)
