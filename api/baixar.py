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
            with yt_dlp.YoutubeDL({'quiet': True, 'noplaylist': True}) as ydl:
                info = ydl.extract_info(url, download=False)
            fmts = []
            for f in info.get('formats', []):
                if f.get('url') and f.get('ext') == 'mp4' and f.get('vcodec') != 'none':
                    fmts.append({'qualidade': f.get('format_note') or str(f.get('height') or '') + 'p', 'url': f['url']})
            if not fmts and info.get('url'):
                fmts = [{'qualidade': 'MP4', 'url': info['url']}]
            self._json({'titulo': info.get('title', 'Vídeo'), 'capa': info.get('thumbnail'), 'formatos': fmts[-6:]})
        except Exception:
            self._json({'erro': 'Não consegui pegar esse vídeo. Confere o link e tenta de novo.'})

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b)
