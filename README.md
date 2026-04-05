
# FlaskChat — Real-Time Multi-Room Chat App

A full-stack real-time chat application built from scratch with Python and Flask. Users can create and join rooms, send messages and files instantly, and manage their experience with a clean responsive UI.

## Features

- Real-time messaging with WebSockets (Flask-SocketIO)
- Multi-room support — create, join by code, or join randomly
- File and image sharing via Cloudinary
- Room locking — creators can lock rooms to prevent new members
- Persistent message history loaded on room entry
- User authentication — signup, login, logout with hashed passwords
- Dark / light theme toggle with localStorage persistence
- Responsive mobile layout with slide-in sidebar
- Reconnection status banner
- Delayed disconnect messages to handle page refreshes

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Flask-SocketIO, Flask-Login |
| Database | SQLite + SQLAlchemy ORM |
| Auth | Werkzeug password hashing (scrypt) |
| File Storage | Cloudinary |
| Frontend | HTML, CSS, Vanilla JS, Socket.IO client |
| Environment | python-dotenv |

## Project Structure

```
App/
├── main.py              # App factory, config, login manager
├── .env                 # Credentials (not committed)
├── requirements.txt
├── website/
│   ├── __init__.py      # Extensions: db, socketio, cloudinary
│   ├── auth.py          # All routes and socket handlers
│   └── models.py        # User, Room, Message models
├── templates/           # Jinja2 HTML templates
└── static/              # CSS and images
```


## Author

Mohamed Aziz Jbali — [GitHub](https://github.com/Okie42673)
```