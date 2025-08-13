from flask import Flask, render_template, request, jsonify, url_for
from gtts import gTTS
from groq import Groq
import os
from time import time


app = Flask(__name__)

API_KEY = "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"

# Lista para almacenar la conversación
conversation_history = []
def speak(text):
    tts = gTTS(text=text, lang='es')
    tts.save("response.mp3")
    os.system("start response.mp3")

def get_ai_response(user_message):
    client = Groq(api_key=API_KEY)

    messages = [{"role": "system", "content": "Responde todas las preguntas únicamente en español, de manera clara y natural."}]
    
    # Añadir la conversación previa
    messages.extend(conversation_history)

    messages.append({"role": "user", "content": user_message})

    # Llamada a la API
    chat_completion = client.chat.completions.create(
        messages=messages,
        model="llama-3.3-70b-versatile",
        max_tokens=200,
        temperature=0.7,
    )
    
    respuesta = chat_completion.choices[0].message.content.replace("*", "").strip()

    conversation_history.append({"role": "user", "content": user_message})
    conversation_history.append({"role": "assistant", "content": respuesta})

    # Limitar el tamaño del historial a las últimas 10 interacciones
    if len(conversation_history) > 20:
        conversation_history.pop(0)

    return respuesta

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    pregunta = data.get("pregunta", "").strip()
    if not pregunta:
        return jsonify({"error": "Pregunta vacía"}), 400

    respuesta = get_ai_response(pregunta)

    # Generar audio
    tts = gTTS(text=respuesta, lang="es")
    audio_path = os.path.join("static", "respuesta.mp3")
    tts.save(audio_path)

    # Agregar timestamp para evitar caché
    audio_url = url_for("static", filename="respuesta.mp3") + f"?t={int(time())}"

    return jsonify({"respuesta": respuesta, "audio_url": audio_url})

if __name__ == '__main__':
    app.run(debug=True)





