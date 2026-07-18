"""
Background Remover — TransHome
Upload an image → get it back with the background removed (transparent PNG).
Runs fully offline after the first model download (rembg / u2net, CPU).
"""
import io
import os
import threading
from pathlib import Path

from flask import Flask, request, send_file, render_template, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 40 * 1024 * 1024   # 40 MB

ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".heic", ".heif"}

# rembg is heavy to import; load it lazily in a background thread so the
# web page is up immediately and the first request doesn't stall the boot.
_session = None
_lock = threading.Lock()
_load_err = None


def _get_session():
    global _session, _load_err
    with _lock:
        if _session is None and _load_err is None:
            try:
                from rembg import new_session
                _session = new_session("u2net")   # downloads once, then cached
            except Exception as e:
                _load_err = str(e)
        return _session


def _warm():
    _get_session()


threading.Thread(target=_warm, daemon=True).start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    if _load_err:
        return jsonify(ready=False, error=_load_err)
    return jsonify(ready=_session is not None)


@app.route("/remove", methods=["POST"])
def remove_bg():
    f = request.files.get("file")
    if not f:
        return jsonify(error="No file uploaded"), 400
    ext = Path(f.filename).suffix.lower()
    if ext not in ALLOWED:
        return jsonify(error="Unsupported image type"), 400

    session = _get_session()
    if session is None:
        return jsonify(error="Model still loading, try again in a moment: "
                             + (_load_err or "")), 503

    try:
        from rembg import remove
        from PIL import Image

        data = f.read()
        # normalize (handles HEIC/webp/etc.) → PNG bytes in, PNG out
        try:
            img = Image.open(io.BytesIO(data)).convert("RGBA")
            buf = io.BytesIO()
            img.save(buf, "PNG")
            data = buf.getvalue()
        except Exception:
            pass   # let rembg try the raw bytes

        out = remove(data, session=session)
        name = Path(f.filename).stem + "_no-bg.png"
        return send_file(io.BytesIO(out), mimetype="image/png",
                         as_attachment=True, download_name=name)
    except Exception as e:
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5010))
    host = os.environ.get("HOST", "0.0.0.0")
    try:
        from waitress import serve
        serve(app, host=host, port=port, threads=4)
    except ImportError:
        app.run(host=host, port=port)
