#!/usr/bin/env python3
"""Packs the built site (everything in cashforcaravans/ except src/) into a
single Cloudflare Worker script, written to the path given as argv[1].
Clean URLs: /areas and /areas/ serve areas/index.html; unknown paths get 404/index.html.
"""
import base64
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
         '.js': 'text/javascript; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg',
         '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml'}

files = {}
for d, dirs, names in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in ('src',) and not x.startswith('.')]
    for n in names:
        ext = os.path.splitext(n)[1]
        if ext not in TYPES:
            continue
        full = os.path.join(d, n)
        rel = '/' + os.path.relpath(full, ROOT).replace(os.sep, '/')
        with open(full, 'rb') as f:
            files[rel] = [TYPES[ext], base64.b64encode(f.read()).decode()]

JS = """const F=%s;
const bin=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const send=(f,status=200)=>new Response(bin(f[1]),{status,headers:{'content-type':f[0],
  'cache-control':f[0].startsWith('text/html')?'no-cache':'public, max-age=3600'}});
export default{async fetch(req){
  const url=new URL(req.url);let p=decodeURIComponent(url.pathname);
  if(p.endsWith('.html')&&p!=='/index.html'){const clean=p.replace(/(index)?\\.html$/,'');if(F[clean+(clean.endsWith('/')?'':'/')+'index.html'])return Response.redirect(url.origin+clean+(clean.endsWith('/')?'':'/'),301);}
  if(F[p])return send(F[p]);
  if(p.endsWith('/')&&F[p+'index.html'])return send(F[p+'index.html']);
  if(!p.endsWith('/')&&F[p+'/index.html'])return Response.redirect(url.origin+p+'/'+url.search,301);
  return send(F['/404/index.html'],404);
}};"""
with open(sys.argv[1], 'w') as f:
    f.write(JS % json.dumps(files))
print(len(files), 'files bundled')
