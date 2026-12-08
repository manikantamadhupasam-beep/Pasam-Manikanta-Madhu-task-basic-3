"""Local-only web interface. No network searches or document storage."""
import argparse
import base64
import html
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from checker import compare

STYLE='''body{font:16px system-ui;background:#f3f6fa;color:#172b42;margin:0}main{max-width:940px;margin:30px auto;background:white;padding:30px;border-radius:16px}h1{margin:0;color:#163c62}textarea{width:100%;height:105px;box-sizing:border-box;padding:12px;border:1px solid #b9c6d3;border-radius:7px;font:15px system-ui}label{display:block;font-weight:600;margin:18px 0 6px}button,a.download{background:#17649c;color:white;border:0;padding:12px 18px;border-radius:7px;text-decoration:none;cursor:pointer}table{width:100%;border-collapse:collapse;margin:18px 0}td,th{text-align:left;padding:12px;border-bottom:1px solid #ddd}.notice{background:#edf3f8;padding:12px;border-radius:6px}small{color:#52677d}'''
def render(query='',sources='',threshold='65',rows=None,error=''):
    esc=html.escape
    results=''
    if rows is not None:
        results='<h2>Similarity report</h2><table><tr><th>Source</th><th>Score</th><th>Word cosine</th><th>Fuzzy</th><th>Decision</th></tr>'
        for r in rows:
            results+=f"<tr><td>{esc(r['source'])}</td><td>{r['score']:.2f}%</td><td>{r['word_cosine']:.2f}%</td><td>{r['fuzzy']:.2f}%</td><td>{'Review' if r['flag'] else 'Below threshold'}</td></tr>"
        results+='</table><h3>Matching passages</h3>'
        for r in rows:
            for p in r['passages']:
                results+=f"<p><b>{esc(r['source'])} — {p['similarity']}%</b><br>Input: {esc(p['input_passage'])}<br>Reference: {esc(p['source_passage'])}</p>"
        encoded=base64.b64encode(json.dumps(rows,indent=2).encode()).decode()
        results+=f'<a class="download" download="similarity_report.json" href="data:application/json;base64,{encoded}">Download JSON report</a>'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>AI Plagiarism Checker</title><style>{STYLE}</style><main><h1>AI Plagiarism Checker</h1><p>Compare text with supplied reference documents.</p><p class="notice">Similarity is a review signal, not proof of plagiarism. No live web search.</p><p role="alert">{esc(error)}</p><form method="post"><label for="query">Text to check</label><textarea id="query" name="query" required>{esc(query)}</textarea><label for="sources">Reference sources (separate documents with a line containing ---)</label><textarea id="sources" name="sources" required>{esc(sources)}</textarea><label for="threshold">Review threshold (%)</label><input id="threshold" type="number" name="threshold" min="1" max="100" step="1" value="{esc(str(threshold))}"> <button>Check similarity</button></form>{results}</main></html>'''

class Handler(BaseHTTPRequestHandler):
    def respond(self,body,status=200):
        b=body.encode(); self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path!='/': self.respond('Not found',404); return
        self.respond(render())
    def do_POST(self):
        if self.path!='/': self.respond('Not found',404); return
        q=s=''; t='65'
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=1000000: raise ValueError('Request is empty or too large.')
            form=parse_qs(self.rfile.read(size).decode('utf-8'),keep_blank_values=True,max_num_fields=8)
            q=form.get('query',[''])[0]; s=form.get('sources',[''])[0]; t=form.get('threshold',['65'])[0]
            import re
            refs={f'Source {i+1}':x for i,x in enumerate(re.split(r'(?m)^\s*---\s*$',s))}
            self.respond(render(q,s,t,compare(q,refs,float(t))))
        except (ValueError,UnicodeError) as exc: self.respond(render(q,s,t,error=str(exc)),400)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8000); a=p.parse_args(); print(f'Open http://127.0.0.1:{a.port}'); HTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
