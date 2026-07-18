# Background Remover

A Flask web app that removes the background from any image and returns a
**transparent PNG** — using [rembg](https://github.com/danielgatis/rembg) with
the `u2net` model. Runs **fully offline** after the model downloads once on
first use. No cloud, no API keys.

## Screenshot

![Background Remover](docs/screenshot.png)

## Features

- **Any image → transparent PNG** in one upload.
- **Offline** after the first run — the `u2net` model is cached locally.
- **Runs locally** — images never leave your machine.

## Requirements

- Python 3.9+
- Packages in [`requirements.txt`](requirements.txt) — Flask, waitress, pillow,
  rembg, onnxruntime.

## Run

```bash
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5010**, upload an image, download the cut-out PNG.

> **First run** downloads the `u2net` model (~170 MB) and can take ~1 minute.
> After that it's instant and offline.

### Model cache location

By default rembg caches the model under your home directory. To keep it
elsewhere (e.g. a specific drive), set `U2NET_HOME` before starting:

```bash
# Windows PowerShell
$env:U2NET_HOME="D:\models\u2net"; python app.py
# macOS / Linux
U2NET_HOME=~/models/u2net python app.py
```

## License

MIT
