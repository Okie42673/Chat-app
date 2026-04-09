from . import db
from flask_login import UserMixin


user_rooms = db.Table('user_rooms',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id')),
    db.Column('room_id', db.Integer, db.ForeignKey('room.id'))
)

class User(db.Model, UserMixin):
    id= db.Column(db.Integer, primary_key=True, unique=True)
    email= db.Column(db.String(150), unique=True)
    password= db.Column(db.String(512))
    username= db.Column(db.String(150))
    #rooms= db.relationship('Room', backref='creator', lazy=True)
    messages= db.relationship('Message', backref='author', lazy=True)
    rooms    = db.relationship('Room', secondary=user_rooms, backref='members')
    display_name = db.Column(db.String(100), nullable=True)
    bio          = db.Column(db.String(300), nullable=True)
    banner_url   = db.Column(db.String(500), nullable=True)
    avatar_url   = db.Column(db.String(500), nullable=True)
    joined_at    = db.Column(db.DateTime,    default=db.func.now())
class Room(db.Model):
    id= db.Column(db.Integer, primary_key=True) 
    code= db.Column(db.String(10), unique=True)
    is_locked = db.Column(db.Boolean, default=False, nullable=False)
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'))
    messages= db.relationship('Message', backref='room', lazy=True)

class Message(db.Model):
    id= db.Column(db.Integer, primary_key=True)
    content= db.Column(db.String(10000), nullable = True)
    file_url= db.Column(db.String(500), nullable = True)
    file_name = db.Column(db.String(300), nullable=True)
    file_type = db.Column(db.String(20),  nullable=True)
    date= db.Column(db.DateTime, default=db.func.now())
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'))
    room_id= db.Column(db.Integer, db.ForeignKey('room.id'))
