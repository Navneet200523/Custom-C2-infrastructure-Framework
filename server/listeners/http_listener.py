from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import sys, os, threading, time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))
from server.db.models import db, Agent, Task
from shared.mitre_mapper import tag_command

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    os.path.dirname(__file__), "../../c2.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("C2_SECRET_KEY", "changeme")
db.init_app(app)

# Agent is considered dead if no beacon in this many seconds
DEAD_THRESHOLD_SECONDS = 15

def monitor_agents():
    """Background thread — marks agents dead if they stop beaconing"""
    while True:
        time.sleep(5)
        with app.app_context():
            try:
                cutoff      = datetime.utcnow() - timedelta(seconds=DEAD_THRESHOLD_SECONDS)
                dead_agents = Agent.query.filter(
                    Agent.last_seen < cutoff,
                    Agent.status == "active"
                ).all()
                for agent in dead_agents:
                    agent.status = "dead"
                    print(f"[!] Agent {agent.id[:8]} marked dead — last seen {agent.last_seen}")
                if dead_agents:
                    db.session.commit()
            except Exception as e:
                print(f"[!] Monitor error: {e}")

@app.route("/beacon", methods=["POST"])
def beacon():
    data     = request.get_json()
    agent_id = data.get("id")
    agent    = Agent.query.get(agent_id)

    if not agent:
        agent = Agent(
            id         = agent_id,
            hostname   = data.get("hostname", "unknown"),
            ip_address = request.remote_addr,
            os         = data.get("os", "unknown"),
            username   = data.get("username", "unknown"),
        )
        db.session.add(agent)
        print(f"[+] New agent: {agent_id[:8]} | {data.get('hostname')}")

    # Always refresh status and last_seen on every beacon
    agent.last_seen = datetime.utcnow()
    agent.status    = "active"

    task_id = data.get("task_id")
    result  = data.get("result")
    if task_id and result:
        task = Task.query.get(task_id)
        if task:
            task.result       = result
            task.status       = "done"
            task.completed_at = datetime.utcnow()
            print(f"[+] Task {task_id} done for {agent_id[:8]}")

    db.session.commit()

    next_task = Task.query.filter_by(
        agent_id=agent_id, status="pending"
    ).order_by(Task.id.asc()).first()

    if next_task:
        print(f"[>] Sending task {next_task.id} to {agent_id[:8]}: {next_task.command}")
        return jsonify({"task_id": next_task.id, "command": next_task.command})
    return jsonify({"command": "sleep"})

@app.route("/task", methods=["POST"])
def queue_task():
    data       = request.get_json()
    agent_id   = data.get("agent_id")
    command    = data.get("command")
    tid, tname = tag_command(command)
    task = Task(agent_id=agent_id, command=command, mitre_tag=f"{tid} - {tname}")
    db.session.add(task)
    db.session.commit()
    print(f"[+] Task queued for {agent_id[:8]}: {command} [{tid}]")
    return jsonify({"status": "queued", "task_id": task.id})

@app.route("/agents")
def list_agents():
    agents = Agent.query.all()
    return jsonify([{
        "id":        a.id,
        "hostname":  a.hostname,
        "ip":        a.ip_address,
        "os":        a.os,
        "user":      a.username,
        "status":    a.status,
        "last_seen": str(a.last_seen)
    } for a in agents])

@app.route("/tasks/<agent_id>")
def list_tasks(agent_id):
    tasks = Task.query.filter_by(agent_id=agent_id).all()
    return jsonify([{
        "id":      t.id,
        "command": t.command,
        "result":  t.result,
        "status":  t.status,
        "mitre":   t.mitre_tag,
        "created": str(t.created_at)
    } for t in tasks])

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("[*] Database ready")

    # Start background monitor thread
    monitor = threading.Thread(target=monitor_agents, daemon=True)
    monitor.start()
    print(f"[*] Agent monitor started — dead threshold: {DEAD_THRESHOLD_SECONDS}s")
    print("[*] C2 listener on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
