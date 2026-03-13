import os
import uuid
from datetime import datetime, timezone, timedelta
from functools import wraps

import bcrypt
import jwt
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from db import init_db, read_users, write_users, read_posts, write_posts

# ── Config ────────────────────────────────────────────────────────────────────
JWT_SECRET = os.environ.get("JWT_SECRET", "foro_secret_key_change_in_production")
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

init_db()


# ── Auth helper ───────────────────────────────────────────────────────────────
def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Token requerido"}), 401
        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expirado"}), 403
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token inválido"}), 403
        request.current_user = payload
        return f(*args, **kwargs)
    return decorated


def make_token(user_id, username):
    payload = {
        "id": user_id,
        "username": username,
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


# ── Auth routes ───────────────────────────────────────────────────────────────
@app.post("/api/register")
def register():
    body = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Usuario y contraseña son requeridos"}), 400
    if len(username) < 3:
        return jsonify({"error": "El usuario debe tener al menos 3 caracteres"}), 400
    if len(username) > 20:
        return jsonify({"error": "El usuario no puede superar los 20 caracteres"}), 400
    if len(password) < 6:
        return jsonify({"error": "La contraseña debe tener al menos 6 caracteres"}), 400
    if len(password) > 20:
        return jsonify({"error": "La contraseña no puede superar los 20 caracteres"}), 400

    db = read_users()
    if any(u["username"].lower() == username.lower() for u in db["users"]):
        return jsonify({"error": "El usuario ya existe"}), 409

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    new_user = {
        "id": str(uuid.uuid4()),
        "username": username,
        "password": hashed,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    db["users"].append(new_user)
    write_users(db)

    token = make_token(new_user["id"], new_user["username"])
    return jsonify({"token": token, "username": new_user["username"]}), 201


@app.post("/api/login")
def login():
    body = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Usuario y contraseña son requeridos"}), 400

    db = read_users()
    user = next((u for u in db["users"] if u["username"].lower() == username.lower()), None)
    if not user:
        return jsonify({"error": "Usuario o contraseña incorrectos"}), 401

    if not bcrypt.checkpw(password.encode(), user["password"].encode()):
        return jsonify({"error": "Usuario o contraseña incorrectos"}), 401

    token = make_token(user["id"], user["username"])
    return jsonify({"token": token, "username": user["username"]})


# ── Posts routes ──────────────────────────────────────────────────────────────
@app.get("/api/posts")
def get_posts():
    db = read_posts()
    sorted_posts = sorted(db["posts"], key=lambda p: p["createdAt"], reverse=True)
    return jsonify(sorted_posts)


@app.post("/api/posts")
@require_auth
def create_post():
    body = request.get_json(silent=True) or {}
    content = (body.get("content") or "").strip()

    if not content:
        return jsonify({"error": "El mensaje no puede estar vacío"}), 400
    if len(content) > 500:
        return jsonify({"error": "El mensaje no puede superar los 500 caracteres"}), 400

    db = read_posts()
    new_post = {
        "id": str(uuid.uuid4()),
        "content": content,
        "author": request.current_user["username"],
        "authorId": request.current_user["id"],
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    db["posts"].append(new_post)
    write_posts(db)
    return jsonify(new_post), 201


@app.delete("/api/posts/<post_id>")
@require_auth
def delete_post(post_id):
    db = read_posts()
    post = next((p for p in db["posts"] if p["id"] == post_id), None)

    if not post:
        return jsonify({"error": "Post no encontrado"}), 404
    if post["authorId"] != request.current_user["id"]:
        return jsonify({"error": "No puedes eliminar mensajes de otros usuarios"}), 403

    db["posts"] = [p for p in db["posts"] if p["id"] != post_id]
    write_posts(db)
    return jsonify({"success": True})


# ── Serve frontend ────────────────────────────────────────────────────────────
@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def serve_frontend(path):
    file_path = os.path.join(FRONTEND_DIR, path)
    if path and os.path.isfile(file_path):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
