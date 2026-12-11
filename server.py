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
        'quiet': True,
        'extract_flat': True,
    }

    results = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(f"scsearch15:{query}", download=False)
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

    return jsonify(results)

@app.route('/stream')
def stream():
    page_url = request.args.get('url', '')
    if not page_url:
        return "No URL", 400

    ydl_opts = {
        'format': 'http_mp3_128/bestaudio[protocol^=http][ext=mp3]/bestaudio[protocol^=http]/bestaudio',
        'quiet': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(page_url, download=False)
            audio_url = info.get('url')
            if not audio_url:
                for f in info.get('formats', []):
                    if f.get('url') and f.get('protocol') in ['http', 'https'] and f.get('ext') == 'mp3':
                        audio_url = f['url']
                        break
            
            if not audio_url:
                return "No direct audio", 404

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            req = requests.get(audio_url, headers=headers, stream=True)
            
            return Response(
                req.iter_content(chunk_size=1024 * 64),
                content_type='audio/mpeg',
                headers={'Accept-Ranges': 'bytes'}
            )
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
    
                          
