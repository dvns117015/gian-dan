#!/usr/bin/env python3
"""Dựng bản PWA trong docs/ từ gian-dan.html. Chạy: python3 build.py"""
import hashlib, json, re
from pathlib import Path
R = Path(__file__).resolve().parent
D = R / 'docs'
s = (R / 'gian-dan.html').read_text('utf-8')

def cut(pattern, new=''):
    global s
    s, n = re.subn(pattern, lambda m: new, s, flags=re.S)
    assert n == 1, (n, pattern)

cut(r'<title>.*?</title>\n')
cut(r'<meta name="claude:viewport.*?>\n')
cut(r'<meta name="claude:search.*?>\n')
cut(r'<link rel="stylesheet" href="https://fonts.*?>\n')
# iOS trước 17.5 chưa hiểu light-dark(): ghi sẵn hai bảng màu
pairs = re.findall(r'(--[\w-]+):light-dark\((#\w+),(#\w+)\)', s)
assert pairs and len(pairs) == s.count('light-dark(')
light = ';'.join(f'{k}:{a}' for k, a, b in pairs)
dark = ';'.join(f'{k}:{b}' for k, a, b in pairs)
fallback = ('@supports not (color:light-dark(#000,#fff)){:root{%s}@media(prefers-color-scheme:dark){:root{%s}}}\n' % (light, dark))
i = s.index('</style>')
s = s[:i] + fallback + '''#install{background:var(--bg);border-radius:14px;padding:16px 18px;max-width:600px;margin-bottom:22px}
html{-webkit-text-size-adjust:100%}button{touch-action:manipulation}
''' + s[i:]
hint = '''<div id="install" hidden><b>Cài lên iPhone trước khi ghi</b><p>Mở trang này bằng Safari, bấm nút Chia sẻ, chọn “Thêm vào MH chính”, rồi mở Giãn dần từ icon mới. Dữ liệu ghi trong Safari không tự chuyển sang app.</p></div>
    '''
mark = '<p class="note" id="warn"'
assert s.count(mark) == 1
s = s.replace(mark, hint + mark)
head = '''<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Giãn dần</title>
<meta name="description" content="Kéo dài dần khoảng cách giữa các lần của một thói quen.">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#57bd98" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#07262a" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Giãn dần"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">
<link rel="stylesheet" href="fonts/fonts.css">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
</head><body>
'''
tail = '''
<script>
{const ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
document.getElementById('install').hidden=!ios||navigator.standalone===true||matchMedia('(display-mode: standalone)').matches;
navigator.storage?.persist?.().catch(()=>{});
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(e=>console.warn(e))}
</script>
</body></html>
'''
(D / 'index.html').write_text(head + s + tail, 'utf-8')
(D / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Giãn dần', 'short_name': 'Giãn dần', 'lang': 'vi', 'id': './', 'start_url': './', 'scope': './',
    'display': 'standalone', 'background_color': '#b9f5cb', 'theme_color': '#57bd98',
    'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)]
           + [{'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False, indent=1), 'utf-8')
(D / '.nojekyll').write_text('')
files = sorted(p for p in D.rglob('*') if p.is_file() and p.name not in ('sw.js', '.nojekyll', '.DS_Store'))
sw = (R / 'src/sw.js').read_text('utf-8')
h = hashlib.sha256(sw.encode())
for p in files:
    h.update(p.relative_to(D).as_posix().encode()); h.update(p.read_bytes())
names = ['./'] + [p.relative_to(D).as_posix() for p in files if p.name != 'index.html']
(D / 'sw.js').write_text(sw.replace('__HASH__', h.hexdigest()[:12]).replace('__FILES__', json.dumps(names)), 'utf-8')
print('Đã dựng docs/, phiên bản', h.hexdigest()[:12], '-', len(names), 'file offline')
