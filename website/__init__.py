from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager, UserMixin
from flask_socketio import SocketIO
import cloudinary


db = SQLAlchemy(session_options={"expire_on_commit": False})
database = "database.db"
socketio = SocketIO()

def create_db(app):
    if not path.exists('website/'+ database):
        with app.app_context():
            db.create_all()
        print('created database')

def configure_cloudinary(app):
    cloudinary.config(
        cloud_name = app.config["CLOUDINARY_CLOUD_NAME"],
        api_key    = app.config["CLOUDINARY_API_KEY"],
        api_secret = app.config["CLOUDINARY_API_SECRET"],
        secure     = True
    )