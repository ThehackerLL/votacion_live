# Votación en vivo para TikTok

Aplicación web que cuenta votos desde los comentarios de un TikTok Live y actualiza el ranking en pantalla en tiempo real.

**Tecnologías:** Python, Flask, Flask-SocketIO, TikTokLive, JavaScript, HTML y CSS.

## Cómo funciona

1. Lee los comentarios de la transmisión en vivo.
2. Busca el nombre de un candidato, sin distinguir mayúsculas ni tildes.
3. Registra un voto por usuario y lo guarda en `votos.json`.
4. Avisa al navegador por Socket.IO, que anima el voto y reordena el ranking.

## Instalación

```bash
pip install -r requirements.txt
python app.py
```

Cambia `unique_id` en `app.py` por tu usuario de TikTok y abre `http://localhost:5000`. Los resultados también están en JSON en `/votos`.
