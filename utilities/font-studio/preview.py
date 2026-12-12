"""Private Cloud preview only. Run one threaded WSGI worker."""

import io
import re
import secrets
import tempfile
import threading
from pathlib import Path

from flask import Flask, abort, request, send_file
from PIL import Image

from font_studio import TARGET, generate
from repertoire import repertoire

BASE = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024
jobs = {}
lock = threading.Lock()
fonts = [(BASE, 3), (BASE.replace("Sans", "Serif"), 3)]


@app.after_request
def headers(response):
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'self'; img-src blob: data:; font-src blob:; style-src 'unsafe-inline'; script-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'",
        }
    )
    return response


@app.get("/")
def home():
    return send_file("preview.html")


@app.get("/studio.js")
def script():
    return send_file("studio.js")


def run(job, data, text, target):
    def progress(i, n):
        if job.get("cancel"):
            raise InterruptedError
        job.update(done=i, total=n)

    try:
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "Studio.ttf"
            report = generate(
                io.BytesIO(data),
                text,
                fonts,
                target,
                out,
                "Ink Studio " + secrets.token_hex(3),
                True,
                True,
                progress,
            )
            if report["invalid"] or report["missing"]:
                job.update(state="error", error="字庫檢查失敗，請改用其他字表。")
                return
            job.update(font=out.read_bytes(), report=report, state="ready")
    except InterruptedError:
        pass
    except ValueError as e:
        message = str(e)
        hint = re.search("confirmation: ([一-鿿]+)", message)
        job.update(
            state="error",
            error="辨識或分字不確定，請核對每個字，依序填入中文並重試。",
            hint=hint[1] if hint else "",
        )
    except Exception:
        job.update(state="error", error="無法處理，請手動填寫文字或更換清晰照片。")


def expire(token):
    with lock:
        job = jobs.pop(token, None)
        if job is not None:
            job["cancel"] = True


@app.post("/job")
def start():
    if request.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"):
        abort(403)
    if request.headers.get("X-Studio") != "confirm" or request.mimetype != "image/png":
        abort(403)
    text = request.headers.get("X-Text", "")
    from urllib.parse import unquote

    text = unquote(text)
    if not re.fullmatch("[一-鿿㐀-䶿]{0,40}", text):
        abort(400)
    scope = request.args.get("scope")
    if scope not in ("proof", "moe", "extended"):
        abort(400)
    data = request.get_data()
    try:
        with Image.open(io.BytesIO(data), formats=["PNG"]) as im:
            if max(im.size) > 2400:
                abort(413)
            im.verify()
    except (OSError, SyntaxError, Image.DecompressionBombError):
        abort(400)
    token = secrets.token_urlsafe(32)
    with lock:
        if len(jobs) >= 8 or any(j["state"] == "running" for j in jobs.values()):
            abort(429)
        jobs[token] = job = dict(state="running", done=0, total=0)
    target = (
        TARGET + "春夏秋冬山川日月手寫字體" if scope == "proof" else repertoire(scope)
    )
    threading.Thread(target=run, args=(job, data, text, target), daemon=True).start()
    timer = threading.Timer(1200, expire, args=(token,))
    timer.daemon = True
    timer.start()
    return dict(token=token)


@app.route("/job", methods=["GET", "DELETE"])
def status():
    token = request.headers.get("X-Studio", "")
    job = jobs.get(token)
    if not job:
        abort(404)
    if request.method == "DELETE":
        expire(token)
        return "", 204
    if "font" in request.args:
        if job["state"] != "ready":
            abort(409)
        return send_file(
            io.BytesIO(job["font"]), mimetype="font/ttf", download_name="Studio.ttf"
        )
    return {k: v for k, v in job.items() if k != "font"}
