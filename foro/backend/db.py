import json
import os

DB_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DB_DIR, "users.json")
POSTS_FILE = os.path.join(DB_DIR, "posts.json")


def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        _write(USERS_FILE, {"users": []})
    if not os.path.exists(POSTS_FILE):
        _write(POSTS_FILE, {"posts": []})


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read_users():
    return _read(USERS_FILE)


def write_users(data):
    _write(USERS_FILE, data)


def read_posts():
    return _read(POSTS_FILE)


def write_posts(data):
    _write(POSTS_FILE, data)
