import os
import base64
from flask import Flask, request, jsonify
from openai import OpenAI

app = Flask(__name__)

client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

@app.route("/analizar", methods=["POST"])
def analizar():
    try:
        imagen = request.files["imagen"]
        b64 = base64.b64encode(imagen.read()).decode("utf-8")

        res = client.chat.completions.create(
            model="deepseek-flash",
            messages=[
                {"role": "system", "content": "Responde en español de forma muy corta y directa."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Resume o responde lo principal de esta imagen."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}", "detail": "auto"}}
                    ]
                }
            ],
            max_tokens=150
        )
        return jsonify({"respuesta": res.choices[0].message.content})
    except Exception as e:
        return jsonify({"respuesta": f"Error: {str(e)}"}), 500