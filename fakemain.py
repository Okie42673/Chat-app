from flask import Flask, render_template, request, session, redirect, url_for
from flask_socketio import join_room, leave_room, send, SocketIO
import random
from string import ascii_uppercase
import datetime
from threading import Timer

app = Flask(__name__)
app.config["SECRET_KEY"] = "Hello"
socketio = SocketIO(app)
rooms = {}
disconnect_timers = {}

def generate_unique_code(n):
    while True:
        code = ''
        for _ in range(n):
            code += random.choice(ascii_uppercase)
        if code not in rooms:
            break
    return code

@app.route("/join", methods = ["GET","POST"])
def home():
    session.clear()
    if request.method == "POST":
        name = request.form.get("name")
        code = request.form.get("code")
        join = request.form.get("join", False)
        create = request.form.get("create", False)
        
        if not name:
            return render_template("home.html", error = "Please enter a name.", code = code, name = name)
        
        if join != False and not code:
            return render_template("home.html", error = "Please enter a code.", code = code, name = name)

        room = code
        if create != False :
            room = generate_unique_code(4)
            rooms[room] = {"members" : 0 , 'messages': []}
        elif code not in rooms:
            return render_template("home.html", error = "room does not exist.", code = code, name = name)

        session["room"] = room
        session["name"] = name
        return redirect(url_for("room"))
    return render_template("home.html")

@app.route("/room")
def room():
    room = session.get("room")
    if room is None or session.get("name") is None or room not in rooms:
        return redirect(url_for("home"))

    return render_template("room.html" ,code = room, messages = rooms[room]["messages"])

@app.route('/signup', methods=["POST","GET"])
def signup():
    return render_template('Signup.html')
@app.route('/', methods=["POST","GET"])
def login():
    if request.method == 'POST':
        pass
    return render_template("login.html")

@socketio.on('message')
def message(data):
    room = session.get("room")
    if room not in rooms:
        return
    
    date = datetime.datetime.now()

    content = {
        "name": session.get("name"),
        "message": data["data"],
        "date": date.strftime("%d/%m/%Y %H:%M"),
        "type": "message"
    }

    send(content , to= room)
    rooms[room]["messages"].append(content)
    print(f"{session.get('name')} said : {data['data']}" , date)

disconnect_timers = {}  # keyed by NAME, not SID

@socketio.on("connect")
def on_connect(auth):
    room = session.get("room")
    name = session.get("name")

    if not room or not name or room not in rooms:
        return

    # cancel pending leave timer for this name
    if name in disconnect_timers:
        disconnect_timers[name].cancel()
        del disconnect_timers[name]
        join_room(room)  # rejoin the room silently
        return           # skip the join announcement — just a refresh

    join_room(room)
    rooms[room]["members"] += 1
    send({
        "name":    name,
        "message": "has entered the room",
        "date":    datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "type":    "system"
    }, to=room)

@socketio.on("disconnect")
def on_disconnect():
    room = session.get("room")
    name = session.get("name")

    if not name or not room:
        return

    def delayed_leave():
        with app.app_context():          # restore Flask context
            if room in rooms:
                rooms[room]["members"] -= 1
                if rooms[room]["members"] < 1:
                    del rooms[room]
                else:
                    socketio.emit("message", {   # use socketio.emit not send()
                        "name":    name,
                        "message": "has left the room",
                        "date":    datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "type":    "system"
                    }, to=room)
            if name in disconnect_timers:
                del disconnect_timers[name]

    timer = Timer(3.0, delayed_leave)
    disconnect_timers[name] = timer
    timer.start()


if __name__ == "__main__":
    socketio.run(app,debug= True)