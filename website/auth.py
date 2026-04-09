from flask import Blueprint, render_template, request, flash, redirect,url_for,session
from .models import User,Room,Message,user_rooms
from werkzeug.security import generate_password_hash, check_password_hash
from . import db,socketio
from flask_login import login_required,logout_user, login_user,current_user
import random
from flask_socketio import join_room, leave_room, send, SocketIO
from string import ascii_uppercase
from datetime import datetime
from threading import Timer
import cloudinary.uploader
from flask import jsonify

ALLOWED_EXTENSIONS = {
    "png": "image", "jpg": "image", "jpeg": "image",
    "gif": "image", "webp": "image",
    "mp4": "video", "webm": "video", "mov": "video",
    "pdf": "file",  "txt": "file",  "doc": "file",
    "docx": "file", "zip": "file"
}

auth = Blueprint('auth', __name__)

def generate_unique_code(n):

    while True:
        code = ''
        for _ in range(n):
            code += random.choice(ascii_uppercase)
        roomcd = Room.query.filter_by(code=code).first()
        if not roomcd:
            break
    return code



@auth.route("/join", methods = ["GET","POST"])
@login_required
def home():
    rooms = Room.query.all()
    usename = current_user.username
    rooma = current_user.rooms
    if request.method == "POST":
        name   = User.query.filter_by(username=usename).first()
        code   = request.form.get("code")
        join   = request.form.get("join")
        create = request.form.get("create")
        rando  = request.form.get("rando")
        roomex = Room.query.filter_by(code=code).first()
        
        
        if join is not None:
            if not code:
                return render_template("home.html", error="Please enter a code.", code=code)
            if not roomex:
                return render_template("home.html", error="Room does not exist.", code=code)
            if roomex.is_locked and current_user not in roomex.members:
                return render_template("home.html", error="This room is locked.", code=code)
            session["room"] = code
            session["name"] = current_user.username
            db.session.refresh(current_user)
            if not any(r.code == code for r in current_user.rooms):
                current_user.rooms.append(roomex)
                db.session.commit()
            return redirect(url_for("auth.room"))

        elif create is not None:
            roomid   = generate_unique_code(5)
            new_room = Room(code=roomid, user_id=current_user.id)
            db.session.add(new_room)
            db.session.flush()
            current_user.rooms.append(new_room)
            db.session.commit()
            session["room"] = roomid
            session["name"] = current_user.username
            return redirect(url_for("auth.room"))

        elif rando is not None and rooms:
            available = [r for r in rooms if r not in current_user.rooms and not r.is_locked]
            if available:
                roome = random.choice(available)
            else:
                return render_template("home.html", error="No available rooms to join.")
            if roome not in current_user.rooms:
                current_user.rooms.append(roome)
                db.session.commit()
            session["room"] = roome.code
            session["name"] = current_user.username
            return redirect(url_for("auth.room"))

        return redirect(url_for("auth.home"))
     

    return render_template("home.html", rooms = rooma)

@auth.route("/my_rooms")
@login_required
def my_rooms():
    rooms = current_user.rooms
    if not rooms:
        return redirect(url_for("auth.home"))
    first_room = rooms[0]
    session["room"] = first_room.code
    session["name"] = current_user.username
    return redirect(url_for("auth.room"))

@auth.route("/room", methods=["GET"])
@login_required
def room():
    roomid = request.args.get("id")
    if roomid:
        session["room"] = roomid
        session["name"] = current_user.username

    roomid = session.get("room")
    if not roomid or not session.get("name"):
        return redirect(url_for("auth.home"))

    room_obj = Room.query.filter_by(code=roomid).first()
    if not room_obj:
        return redirect(url_for("auth.home"))

    messages = Message.query.filter_by(room_id=room_obj.id).order_by(Message.date.asc()).all()
    rooms    = current_user.rooms

    return render_template("room.html", code=roomid, messages=messages, rooms=rooms, room_obj=room_obj)

@auth.route('/', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email = email).first()
        
        if user:
            passwordusr = user.password
            if check_password_hash(passwordusr, password):
                login_user(user, remember=True)
                return redirect(url_for('auth.home'))
            else:
                flash("Password Incorrect", category="Error")

        else:
            flash("Email does not exist", category="Error")

    return render_template("login.html",user= current_user)

@auth.route('/logout')
@login_required
def logout():
    
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/leave_room', methods=['POST', 'GET'])
@login_required
def leaveRoom():
    room = session.get("room")
    if room:
        roomdel = Room.query.filter_by(code=room).first()
        if roomdel:
            try:    
                current_user.rooms.remove(roomdel)
                db.session.commit()
            except (ValueError, Exception):
                db.session.rollback()
                db.session.expire_all()
    session.pop("room", None)
    session.pop("name", None)
    rooms = current_user.rooms
    if rooms:
        first_room = Room.query.filter_by(id=rooms[0].id).first()
        messages   = Message.query.filter_by(room_id=first_room.id).order_by(Message.date.asc()).all()
        session["room"] = first_room.code
        return render_template('room.html', code=first_room.code, messages=messages, rooms=rooms, room_obj=first_room)
    return render_template('home.html')

@auth.route('/signup', methods=["POST","GET"])
def signup():
    if request.method=="POST":
        email = request.form.get("email")
        user_name = request.form.get("username")
        password1 = request.form.get("password1")
        password2 = request.form.get("password2")
        usermail = User.query.filter_by(email=email).first()
        usernm = User.query.filter_by(username=user_name).first()
        if usermail:
            flash("This email is already in use")
        elif usernm:
            flash("you cannot have this username")
        elif password1 != password2:
            flash("password does not match")
        elif len(password1)<7:
            flash("password too short")
        else:
            new_user = User(email = email, username=user_name, password=generate_password_hash(password1, method="scrypt"))
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user,remember=True)
            return redirect(url_for('auth.home'))
        
    return render_template("Signup.html", user=current_user)



@socketio.on('message')
def message(data):
    room = session.get("room")
    roomex = Room.query.filter_by(code=room).first()
    if not roomex:
        return
    
    date = datetime.now()

    content = {
        "name": session.get("name"),
        "message": data["data"],
        "date": date.strftime("%d/%m/%Y %H:%M"),
        "type": "message"
    }

    new_msg = Message(
        content = data["data"],
        user_id = current_user.id,
        room_id = roomex.id
    )
    db.session.add(new_msg)
    db.session.commit()
    send(content , to= room)

    room_obj  = Room.query.filter_by(code=room).first()

    print(f"{session.get('name')} said : {data['data']}" , date)

@auth.route("/toggle_lock", methods=["POST"])
@login_required
def toggle_lock():
    room_code = session.get("room")
    room_obj  = Room.query.filter_by(code=room_code).first()
    if not room_obj or room_obj.user_id != current_user.id:
        return redirect(url_for("auth.room"))
    room_obj.is_locked = not room_obj.is_locked
    db.session.commit()
    return redirect(url_for("auth.room"))

disconnect_timers = {}      

@socketio.on("manual_leave")
def on_manual_leave():
    name = session.get("name")
    if name and name in disconnect_timers:
        disconnect_timers[name].cancel()
        del disconnect_timers[name]


@socketio.on("connect")
def on_connect(auth):
    room = session.get("room")
    name = session.get("name")
    print("SOCKET CONNECT - room:", room, "name:", name)
    roomex = Room.query.filter_by(code=room).first()
    print("SOCKET ROOMEX:", roomex)

    if not room or not name or not roomex:
        return

    join_room(room)
    
    send({
        "name":    name,
        "message": "has entered the room",
        "date":    datetime.now().strftime("%d/%m/%Y %H:%M"),
        "type":    "system"

    }, to=room)


@socketio.on("disconnect")
def on_disconnect():
    room = session.get("room")
    name = session.get("name")
    if not name or not room:
        return

    if name in disconnect_timers:
        return  # beforeunload already handled it

    from flask import current_app
    app = current_app._get_current_object()

    def delayed_leave():
        with app.app_context():
            roomex = Room.query.filter_by(code=room).first()
            if roomex:
                socketio.emit("message", {
                    "name":    name,
                    "message": "has left the room",
                    "date":    datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "type":    "system"
                }, to=room)
            disconnect_timers.pop(name, None)

    timer = Timer(3.0, delayed_leave)
    disconnect_timers[name] = timer
    timer.start()

@auth.route("/upload", methods=["POST"])
@login_required
def upload_file():
    uploaded = request.files.get("file")
    if not uploaded or uploaded.filename == "":
        return jsonify({"error": "No file selected"}), 400

    ext = uploaded.filename.rsplit(".", 1)[-1].lower() if "." in uploaded.filename else ""
    category = ALLOWED_EXTENSIONS.get(ext)
    if not category:
        return jsonify({"error": "File type not allowed"}), 400

    uploaded.seek(0, 2)
    size = uploaded.tell()
    uploaded.seek(0)
    if size > 10 * 1024 * 1024:
        return jsonify({"error": "File too large"}), 400

    room_code = session.get("room")
    room_obj  = Room.query.filter_by(code=room_code).first()
    if not room_obj:
        return jsonify({"error": "Not in a room"}), 400

    result   = cloudinary.uploader.upload(uploaded, resource_type="auto", folder="chat_app")
    file_url = result["secure_url"]

    new_msg = Message(
        content   = None,
        file_url  = file_url,
        file_name = uploaded.filename,
        file_type = category,
        user_id   = current_user.id,
        room_id   = room_obj.id
    )
    db.session.add(new_msg)
    db.session.commit()

    socketio.emit("message", {
        "name":      current_user.username,
        "file_url":  file_url,
        "file_name": uploaded.filename,
        "file_type": category,
        "date":      datetime.now().strftime("%d/%m/%Y %H:%M"),
        "type":      "file"
    }, to=room_code)

    return jsonify({"success": True}), 200

@auth.route("/profile/<username>")
@login_required
def profile(username):
    user = User.query.filter_by(username=username).first()
    if not user:
        return redirect(url_for("auth.home"))
    
    message_count = Message.query.filter_by(user_id=user.id).count()
    room_count    = Room.query.filter_by(user_id=user.id).count()
    is_own_profile = current_user.id == user.id

    return render_template("profile.html",
        user           = user,
        message_count  = message_count,
        room_count     = room_count,
        is_own_profile = is_own_profile
    )

@auth.route("/profile/edit", methods=["GET", "POST"])
@login_required
def profile_edit():
    if request.method == "POST":
        display_name = request.form.get("display_name", "").strip()
        bio          = request.form.get("bio", "").strip()
 
        
        current_user.display_name = display_name or None
        current_user.bio          = bio or None
 
        
        avatar_file = request.files.get("avatar")
        if avatar_file and avatar_file.filename != "":
            try:
                result = cloudinary.uploader.upload(
                    avatar_file,
                    resource_type = "image",
                    folder        = "chat_app/avatars",
                    transformation = [{"width": 200, "height": 200, "crop": "fill", "gravity": "face"}]
                )
                current_user.avatar_url = result["secure_url"]
            except Exception as e:
                flash(f"Avatar upload failed: {str(e)}")
 
        
        banner_file = request.files.get("banner")
        if banner_file and banner_file.filename != "":
            try:
                result = cloudinary.uploader.upload(
                    banner_file,
                    resource_type = "image",
                    folder        = "chat_app/banners",
                    transformation = [{"width": 1200, "height": 400, "crop": "fill"}]
                )
                current_user.banner_url = result["secure_url"]
            except Exception as e:
                flash(f"Banner upload failed: {str(e)}")
 
        db.session.commit()
        return redirect(url_for("auth.profile", username=current_user.username))
 
    return render_template("profile_edit.html")
 