from flask import Flask, request, Response
import edge_tts, asyncio, os
app = Flask(__name__)

PORT = int(os.environ.get("TTS_PORT") or 8100)  # 可用环境变量 TTS_PORT 覆盖

def _r(body, status=200, mime="audio/mpeg"):
    r = Response(body, status=status, mimetype=mime)
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "*"
    r.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return r

@app.route("/api/tts", methods=["POST", "OPTIONS"])
def tts():
    if request.method == "OPTIONS":  # 跨域预检
        return _r(b"", 204, "text/plain")
    d = request.get_json(force=True, silent=True) or {}
    text = (d.get("text") or "").strip()
    if not text:
        return _r(b'{"error":"no text"}', 400, "application/json")
    voice = d.get("voice") or "zh-CN-XiaoxiaoNeural"
    rate = float(d.get("rate") or 1)
    pct = f"{int((rate-1)*100):+d}%"
    buf = asyncio.run(_gen(text, voice, pct))
    return _r(buf)

async def _gen(text, voice, rate):
    out = b""
    async for c in edge_tts.Communicate(text, voice, rate=rate).stream():
        if c["type"] == "audio": out += c["data"]
    return out

app.run("127.0.0.1", PORT)
