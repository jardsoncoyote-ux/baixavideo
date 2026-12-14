from http.server import BaseHTTPRequestHandler
import json
import yt_dlp

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            url = (data.get('url') or '').strip()
            if not url.startswith('http'):
                return self._json({'erro': 'Cola um link válido.'})
            with yt_dlp.YoutubeDL({'quiet': True, 'noplaylist': True, 'extractor_args': {'youtube': {'player_client': ['android', 'ios', 'web']}}, 'http_headers': {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}}) as ydl:
                info = ydl.extract_info(url, download=False)
            por_altura = {}
            for f in info.get('formats', []):
                if f.get('url') and f.get('ext') == 'mp4' and f.get('vcodec') != 'none' and f.get('height'):
                    h = f['height']
                    if h not in por_altura or (f.get('filesize') or 0) > (por_altura[h].get('filesize') or 0):
                        por_altura[h] = f
            fmts = []
            for h in sorted(por_altura, reverse=True):
                f = por_altura[h]
                mb = f.get('filesize') or f.get('filesize_approx')
                rotulo = str(h) + 'p' + (' · ' + str(round(mb / 1048576, 1)) + ' MB' if mb else '')
                fmts.append({'qualidade': rotulo, 'url': f['url']})
            audios = [f for f in info.get('formats', []) if f.get('url') and f.get('acodec') != 'none' and f.get('vcodec') == 'none']
            if audios:
                melhor = max(audios, key=lambda f: f.get('abr') or 0)
                fmts.append({'qualidade': 'Só o áudio (MP3)', 'url': melhor['url']})
            if not fmts and info.get('url'):
                fmts = [{'qualidade': 'MP4', 'url': info['url']}]
            self._json({'titulo': info.get('title', 'Vídeo'), 'capa': info.get('thumbnail'), 'formatos': fmts})
        except Exception:
            self._json({'erro': 'Não consegui pegar esse vídeo. Confere o link e tenta de novo.'})

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b)
