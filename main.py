from flask import Flask
from flask_login import LoginManager
from website import db, socketio, configure_cloudinary
from website.auth import auth
from website.models import User
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "website", "database.db")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.register_blueprint(auth)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'


app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
app.config["CLOUDINARY_CLOUD_NAME"] = os.environ.get("CLOUDINARY_CLOUD_NAME")
app.config["CLOUDINARY_API_KEY"]    = os.environ.get("CLOUDINARY_API_KEY")
app.config["CLOUDINARY_API_SECRET"] = os.environ.get("CLOUDINARY_API_SECRET")

socketio.init_app(app)
configure_cloudinary(app)

 
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    socketio.run(app, debug=True)
