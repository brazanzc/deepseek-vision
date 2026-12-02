import os
import json
import base64
import urllib.request
import urllib.error
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def analizar(path):
    if request.method == "GET":
        return jsonify({"ok": True, "mensaje": "API activa"})

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return jsonify({"respuesta": "Falta configurar DEEPSEEK_API_KEY en Vercel."}), 500

    texto = request.form.get("texto", "").strip()
    imagen = request.files.get("imagen")

    if not texto and not imagen:
        return jsonify({"respuesta": "Envía al menos una imagen o un texto."}), 400

    try:
        contenido_usuario = []

        if texto:
            contenido_usuario.append({"type": "text", "text": texto})
        else:
            contenido_usuario.append({"type": "text", "text": "Resume o responde lo principal de esta imagen."})

        if imagen:
            b64 = base64.b64encode(imagen.read()).decode("utf-8")
            contenido_usuario.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}", "detail": "auto"}
            })

        payload = {
            "model": "deepseek-flash",
            "messages": [
                {"role": "system", "content": "Responde en español de forma muy corta y directa."},
                {"role": "user", "content": contenido_usuario}
            ],
            "max_tokens": 200
        }

        req = urllib.request.Request(
            "https://api.deepseek.com/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=50) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return jsonify({"respuesta": data["choices"][0]["message"]["content"]})

    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="ignore")
        return jsonify({"respuesta": f"Error DeepSeek ({e.code}): {detalle}"}), 500
    except Exception as e:
        return jsonify({"respuesta": f"Error servidor: {str(e)}"}), 500