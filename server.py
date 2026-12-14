from http.server import BaseHTTPRequestHandler, HTTPServer
import json, subprocess, os, urllib.parse
YT='yt-dlp'
HTML=open(os.path.join(os.path.dirname(__file__),'index.html'),'rb').read()
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/' or self.path=='/index.html':
            self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(HTML)
        else: self.send_response(404); self.end_headers()
    def do_POST(self):
        if self.path!='/baixar': self.send_response(404); self.end_headers(); return
        data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        url=data.get('url','').strip()
        if not url.startswith('http'):
            self._json({'erro':'Cola um link válido.'}); return
        r=subprocess.run([YT,'-j','--no-playlist',url],capture_output=True,text=True,timeout=120)
        if r.returncode!=0:
            self._json({'erro':'Não consegui pegar esse vídeo. Confere o link e tenta de novo.'}); return
        info=json.loads(r.stdout)
        fmts=[]
        for f in info.get('formats',[]):
            if f.get('url') and f.get('ext')=='mp4' and f.get('vcodec')!='none':
                fmts.append({'qualidade':f.get('format_note') or str(f.get('height') or '')+'p','url':f['url']})
        if not fmts and info.get('url'): fmts=[{'qualidade':'MP4','url':info['url']}]
        self._json({'titulo':info.get('title','Vídeo'),'capa':info.get('thumbnail'),'formatos':fmts[-6:]})
    def _json(self,obj):
        b=json.dumps(obj).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
print('Rodando em http://localhost:8000')
HTTPServer(('0.0.0.0',int(os.environ.get('PORT',8000))),H).serve_forever()
