import os
import requests
from flask import Flask, request, render_template

app = Flask(__name__, template_folder="../templates")

# Default tracked usernames (edit this list!)
DEFAULT_USERS = [
    "builderman",
    "Roblox",
    "Shedletsky"
]

def get_userid(username):
    url = f"https://api.roblox.com/users/get-by-username?username={username}"
    r = requests.get(url).json()
    return r.get("Id")

def get_presence(user_ids):
    url = "https://presence.roblox.com/v1/presence/users"
    data = {"userIds": user_ids}
    r = requests.post(url, json=data).json()
    return r.get("userPresences", [])

@app.route("/", methods=["GET"])
def index():
    q = request.args.get("q", "").strip()
    refresh = request.args.get("refresh", "30")
    theme = request.args.get("theme", "dark")

    usernames = q.split(",") if q else DEFAULT_USERS

    # Resolve usernames to IDs
    user_map = {}
    for u in usernames:
        uid = get_userid(u.strip())
        if uid:
            user_map[u.strip()] = uid

    presences = get_presence(list(user_map.values()))

    # Map presenceType codes to text
    status_map = {
        0: "Offline",
        1: "Online",
        2: "In Game",
        3: "In Studio"
    }

    user_status = []
    for p in presences:
        uname = next((k for k, v in user_map.items() if v == p["userId"]), str(p["userId"]))
        user_status.append({
            "username": uname,
            "status": status_map.get(p["userPresenceType"], "Unknown"),
            "lastLocation": p.get("lastLocation", "")
        })

    return render_template("index.html",
                           users=user_status,
                           refresh=refresh,
                           theme=theme)
