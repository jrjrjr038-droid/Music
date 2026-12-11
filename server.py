from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
import yt_dlp
import requests

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return send_file('player.html')

@app.route('/search')
def search():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])

    ydl_opts = {
        'format': 'bestaudio/best',
        'noplaylist': True,
        'quiet': True,
        'extract_flat': True,
    }

    results = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            # Ищем сначала в SoundCloud (работает быстрее и реже блокируется)
            info = ydl.extract_info(f"scsearch10:{query}", download=False)
            for entry in info.get('entries', []):
                if entry and entry.get('url'):
                    results.append({
                        'title': entry.get('title', 'Без названия'),
                        'artist': entry.get('uploader', 'Артист'),
                        'cover': entry.get('thumbnail', ''),
                        'page_url': entry.get('url')
                    })
        except Exception:
            pass

        # Если мало результатов, дополняем поиском из YouTube
        if len(results) < 5:
            try:
                yt_info = ydl.extract_info(f"ytsearch8:{query}", download=False)
                for entry in yt_info.get('entries', []):
                    if entry and entry.get('url'):
                        results.append({
                            'title': entry.get('title', 'Без названия'),
                            'artist': entry.get('uploader', 'YouTube'),
                            'cover': entry.get('thumbnail', ''),
                            'page_url': entry.get('url')
                        })
            except Exception:
                pass

    return jsonify(results)

@app.route('/stream')
def stream():
    page_url = request.args.get('url', '')
    if not page_url:
        return "No URL", 400

    ydl_opts = {
        'format': 'bestaudio/best',
        'quiet': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(page_url, download=False)
            audio_url = info.get('url')
            if not audio_url:
                return "No stream", 404
            
            req = requests.get(audio_url, stream=True)
            return Response(req.iter_content(chunk_size=1024*64), content_type=req.headers.get('content-type', 'audio/mpeg'))
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
                          
