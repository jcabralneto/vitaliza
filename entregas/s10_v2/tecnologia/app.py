"""Aplicativo local. O navegador seleciona um assinante e o servidor gera a mensagem no Mac."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import csv,json,math,subprocess,tempfile,hashlib,sys,webbrowser,threading,os
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
def customer(customer_id):
    with (ROOT/'perfis.csv').open() as stream:
        for row in csv.DictReader(stream):
            if row['perfil_id']==customer_id:
                return {key:row[key] for key in ['persona','grupo','score','atividades','tempo_assinatura_dias']}
    raise ValueError('Perfil inexistente.')
def generate(cliente,motor):
    if cliente['grupo']!='Convite':
        raise ValueError('Contato bloqueado na política do piloto.')
    from inferencia import gerar
    return gerar(cliente)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/','/App_Vitaliza.html'): self.send_error(404);return
        data=(ROOT/'App_Vitaliza.html').read_bytes()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(data)
    def do_POST(self):
        try:
            if self.path!='/api/mensagem':self.send_error(404);return
            origin=self.headers.get('Origin')
            if origin and origin!=('http://'+self.headers['Host']):self.send_error(403);return
            size=int(self.headers.get('Content-Length',0))
            if not 1<=size<=100:raise ValueError('Entrada inválida.')
            req=json.loads(self.rfile.read(size)); data=generate(customer(req['id']),req.get('motor','local'))
            status=200
        except Exception as exc:
            data={'erro':str(exc)};status=400
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.end_headers();self.wfile.write(json.dumps(data,ensure_ascii=False).encode())
if __name__=='__main__':
    httpd=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    addr=f'http://127.0.0.1:{httpd.server_port}'
    print(addr,flush=True)
    if not os.environ.get('VITALIZA_SEM_NAVEGADOR'): webbrowser.open(addr)
    httpd.serve_forever()
