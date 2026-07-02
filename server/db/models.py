from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Agent(db.Model):
    __tablename__ = "agents"
    id          = db.Column(db.String(36), primary_key=True)
    hostname    = db.Column(db.String(128))
    ip_address  = db.Column(db.String(45))
    os          = db.Column(db.String(64))
    username    = db.Column(db.String(64))
    status      = db.Column(db.String(16), default="active")
    last_seen   = db.Column(db.DateTime, default=datetime.utcnow)
    tasks       = db.relationship("Task",        backref="agent", lazy=True)
    file_reqs   = db.relationship("FileRequest", backref="agent", lazy=True)

class Task(db.Model):
    __tablename__ = "tasks"
    id           = db.Column(db.Integer, primary_key=True)
    agent_id     = db.Column(db.String(36), db.ForeignKey("agents.id"))
    command      = db.Column(db.Text)
    result       = db.Column(db.Text)
    status       = db.Column(db.String(16), default="pending")
    mitre_tag    = db.Column(db.String(64))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

class FileRequest(db.Model):
    __tablename__ = "file_requests"
    id          = db.Column(db.Integer, primary_key=True)
    agent_id    = db.Column(db.String(36), db.ForeignKey("agents.id"))
    path        = db.Column(db.Text)
    status      = db.Column(db.String(16), default="pending")
    content_b64 = db.Column(db.Text)
    filename    = db.Column(db.String(256))
    size_bytes  = db.Column(db.Integer)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = "notifications"
    id         = db.Column(db.Integer, primary_key=True)
    type       = db.Column(db.String(32))
    message    = db.Column(db.Text)
    agent_id   = db.Column(db.String(36))
    seen       = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
