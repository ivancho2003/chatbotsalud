from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from ia_client import chat
from rag_engine import rag

app = Flask(__name__)
CORS(app)

rag_inicializado = False


@app.before_request
def iniciar():
    global rag_inicializado
    if not rag_inicializado:
        print("Inicializando motor RAG...")
        rag.inicializar()
        rag_inicializado = True
        print("Servidor listo.")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json()
    mensaje = data.get("mensaje", "").strip()

    if not mensaje:
        return jsonify({"respuesta": "Por favor escribe un mensaje."})

    contexto = rag.buscar(mensaje) if rag_inicializado else ""
    respuesta = chat(mensaje, contexto)

    return jsonify({"respuesta": respuesta})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "rag": rag_inicializado})


if __name__ == "__main__":
    app.run(debug=True, port=8080, host="127.0.0.1")
