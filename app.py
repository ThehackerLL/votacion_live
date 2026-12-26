from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO
from TikTokLive import TikTokLiveClient
from TikTokLive.events import CommentEvent
import json
import threading
import unicodedata
import re

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# ── Carga candidatos ──────────────────────────────────────────
with open("votos.json", "r", encoding="utf-8") as f:
    candidatos = json.load(f)

votantes = set()

def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = re.sub(r"[\u0300-\u036f]", "", texto)
    return texto

def guardar_votos():
    with open("votos.json", "w", encoding="utf-8") as f:
        json.dump(candidatos, f, ensure_ascii=False, indent=2)

def get_ranking():
    agrupado = {}
    for clave, datos in candidatos.items():
        nombre = datos["nombre"]
        if nombre not in agrupado:
            agrupado[nombre] = {
                "nombre": nombre,
                "votos": datos["votos"],
                "color": datos["color"],
                "imagen": datos["imagen"]
            }
    
    return sorted(agrupado.values(), key=lambda x: x["votos"], reverse=True)

def procesar_comentario(usuario_id, usuario_nombre, comentario):
    if usuario_id in votantes:
        return

    comentario_norm = normalizar(comentario)

    for clave, datos in candidatos.items():
        if normalizar(clave) in comentario_norm:
            votantes.add(usuario_id)
            candidatos[clave]["votos"] += 1
            guardar_votos()

            ranking = get_ranking()
            candidato_actualizado = next(
                (c for c in ranking if c["nombre"] == datos["nombre"]), None
            )

            socketio.emit("nuevo_voto", {
                "candidato": datos["nombre"],
                "votos": candidato_actualizado["votos"] if candidato_actualizado else datos["votos"],
                "color": datos["color"],
                "imagen": datos["imagen"],
                "votante": usuario_nombre
            })
            print(f"✅ {usuario_nombre} votó por {datos['nombre']}")
            break

def iniciar_tiktok():
    client = TikTokLiveClient(unique_id="drovan49")

    @client.on(CommentEvent)
    async def on_comment(event: CommentEvent):
        procesar_comentario(
            str(event.user.unique_id),
            event.user.nickname,
            event.comment
        )

    print("🔴 Conectando a TikTok Live...")
    client.run()

@app.route("/")
def home():
    ranking = get_ranking()
    return render_template("index.html", ranking=ranking)

@app.route("/votos")
def ver_votos():
    return jsonify(get_ranking())

if __name__ == "__main__":
    hilo = threading.Thread(target=iniciar_tiktok, daemon=True)
    hilo.start()
    socketio.run(app, debug=False, port=5000)