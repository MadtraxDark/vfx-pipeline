# Serve em 127.0.0.1:8765, por 3 minutos, SOMENTE os PNGs VFX_*.png de Saved/VFXExport/final
# (a PASTA_SAIDA de montar_alfa.py e do flipbook)
import unreal, os, time, http.server

PREFIXO = 'VFX_'  # mesmo prefixo maiusculo que montar_alfa.py grava
BASE = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VFXExport/final/'
DADOS = {'/' + n: open(BASE + n, 'rb').read() for n in os.listdir(BASE) if n.startswith(PREFIXO) and n.endswith('.png')}
assert DADOS, 'nenhum ' + PREFIXO + '*.png em ' + BASE

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        d = DADOS.get(self.path)
        if d is None:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'image/png')
        self.send_header('Content-Length', str(len(d)))
        self.end_headers()
        self.wfile.write(d)
        unreal.log('VFX_HTTP servido ' + self.path)
    def log_message(self, *a):
        pass

srv = http.server.HTTPServer(('127.0.0.1', 8765), H)
srv.timeout = 0
fim = time.time() + 180
estado = {}

def tick(dt):
    srv.handle_request()
    if time.time() > fim:
        unreal.unregister_slate_post_tick_callback(estado['h'])
        srv.server_close()
        unreal.log('VFX_HTTP encerrado')

estado['h'] = unreal.register_slate_post_tick_callback(tick)
unreal.log('VFX_HTTP ativo na porta 8765')
