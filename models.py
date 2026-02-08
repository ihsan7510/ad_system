from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(120), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)  # 'image' or 'video'
    duration = db.Column(db.Integer, default=10) # Duration in seconds for images
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    motion_enabled = db.Column(db.Boolean, default=True)
    motion_timeout = db.Column(db.Integer, default=30) # Seconds to play after motion stops
    primary_color = db.Column(db.String(7), default='#007bff') # Hex color
    bg_color = db.Column(db.String(7), default='#121212') # Hex color
    image_duration = db.Column(db.Integer, default=10) # Global duration for images

