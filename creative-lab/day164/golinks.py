from flask import Flask, redirect, abort

app = Flask(__name__)

LINKS = {
    "FB1": "https://schabzin.github.io/store-sample/?utm_source=facebook&utm_campaign=december",
    "TT1": "https://schabzin.github.io/store-sample/?utm_source=tiktok&utm_campaign=december",
    "WA1": "https://schabzin.github.io/store-sample/?utm_source=whatsapp&utm_campaign=december",
}

def clean(code):
    """People type codes: ' fb1 ' -> 'FB1'. None if nothing usable."""
    code = (code or "").strip().upper()
    return code or None


@app.route("/go/<code>")
def go(code):
    code = clean(code)
    if code is None or code not in LINKS:
        abort(404)
    return redirect(LINKS[code], code=302)