import re, sys, pathlib, subprocess, markdown
import json
JOBS=[]

ROOT = pathlib.Path('/home/user/Polish/thriller')
OUT = ROOT / 'download'
OUT.mkdir(exist_ok=True)

LANGS = [
    ('en_us', 'NEED TO KNOW', '영어(미국)', 'Need_to_Know_영어'),
    ('ru', 'СВОИ', '러시아어', 'Svoi_러시아어'),
    ('es', 'DOBLE FONDO', '스페인어', 'Doble_fondo_스페인어'),
    ('it', 'DIETROLOGIA', '이탈리아어', 'Dietrologia_이탈리아어'),
    ('fr', 'INGÉRENCES', '프랑스어', 'Ingerences_프랑스어'),
    ('de', 'DER MAULWURF', '독일어', 'Der_Maulwurf_독일어'),
]

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 20mm; }
body { font-family: 'Noto Sans CJK KR', sans-serif; font-size: 9.6pt; line-height: 1.6; color: #222; }
h1, h2, h3 { font-family: 'Noto Serif CJK KR', serif; color: #111; font-weight: 600; }
h1 { font-size: 20pt; border-bottom: 1.5px solid #8a6d2f; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 15pt; margin-top: 22px; border-bottom: 1px solid #8a6d2f; padding-bottom: 4px; }
h3 { font-size: 12pt; margin-top: 18px; color: #3a3a3a; }
.chapter { page-break-before: always; }
.kicker { color: #8a6d2f; letter-spacing: .25em; font-size: 9pt; margin-bottom: 4px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 8.8pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #f4efe3; color: #5b4718; text-align: left; font-weight: 600; }
th, td { border-bottom: 1px dotted #c9bfa6; padding: 4px 6px; vertical-align: top; }
blockquote { border-left: 3px solid #8a6d2f; margin: 8px 0; padding: 4px 12px; color: #555; background: #faf8f2; }
code { font-family: 'Noto Sans Mono CJK KR', monospace; font-size: 8.6pt; background: #f3f1ec; padding: 0 3px; }
pre { background: #f6f4ef; border-left: 3px solid #8a6d2f; padding: 8px 10px; white-space: pre-wrap; font-size: 8.2pt; }
pre code { background: none; }
strong { color: #111; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }
.cover .logo { color: #8a6d2f; letter-spacing: .45em; font-size: 15pt; }
.cover .big { font-family: 'Noto Serif CJK KR', serif; font-size: 34pt; margin: 22px 0 10px; }
.cover .sub { font-size: 13pt; color: #444; }
.cover .line { margin-top: 60px; font-size: 10pt; }
.toc h1 { border-bottom: 1.5px solid #8a6d2f; }
.toc div { border-bottom: 1px dotted #c9bfa6; padding: 7px 0; font-size: 10.5pt; }
.toc span { color: #8a6d2f; display: inline-block; width: 90px; }
"""

def md2html(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]+\.md\)', r'\1', text)  # strip internal md links
    return markdown.markdown(text, extensions=['tables', 'fenced_code'])

guide = (ROOT / '00_공통_집필_가이드.md').read_text()
guide = re.sub(r'^# .*\n', '', guide, count=1)

def build(lang, logo, lname, fname):
    bible = (ROOT / lang / '01_시리즈_바이블.md').read_text()
    title_line = bible.splitlines()[0].lstrip('# ').strip()
    series = re.sub(r'^\W+', '', title_line.split(' — ')[0]).replace('*', '').strip()
    body = re.sub(r'^# .*\n', '', bible, count=1)
    # split bible: sections 1-4 = 기획 개요, section 5 = 부별 구성
    head, parts = body.split('## 5. 부별 구성', 1)
    part_titles = re.findall(r'^### (.+)$', parts, re.M)
    toc = ''.join(f'<div><span>{n}</span>{t}</div>' for n, t in
                  [('Ⅰ', '기획 개요 · 인물 · 실제 → 작중 대응표')] +
                  [(f'{i+1}부', re.sub(r'^\d부 ', '', t)) for i, t in enumerate(part_titles)] +
                  [('부록', '공통 집필 가이드')])
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<section class="cover"><div class="logo">{logo}</div><div class="big">기획서</div>
<div class="sub">{series}</div>
<div class="line">{lname} 정치첩보 스릴러 대화문 · 5부 × 15화 · 화당 150턴 · 2019~2026</div></section>
<section class="toc chapter"><h1>차례</h1>{toc}</section>
<section class="chapter"><div class="kicker">{logo} — 기획 개요</div><h1>{series}</h1>{md2html(head)}</section>
"""
    for chunk in re.split(r'(?=^### )', parts, flags=re.M):
        if not chunk.strip():
            continue
        t = re.match(r'^### (.+)$', chunk, re.M)
        rest = chunk[t.end():] if t else chunk
        html += f'<section class="chapter"><div class="kicker">{logo} — 부별 구성</div><h1>{t.group(1) if t else ""}</h1>{md2html(rest)}</section>'
    html += f'<section class="chapter"><div class="kicker">{logo} — 부록</div><h1>공통 집필 가이드</h1>{md2html(guide)}</section></body></html>'
    hp = OUT / f'.{fname}.html'
    hp.write_text(html)
    footer = f'<div style="width:100%;text-align:center;font-size:7pt;color:#777;font-family:Noto Sans CJK KR">{logo} · <span class="pageNumber"></span></div>'
    JOBS.append({'html': str(hp), 'pdf': str(OUT / f'{fname}_기획서.pdf'), 'footer': footer})
    # editable DOCX with the same content
    md_all = f'# {series} 기획서\n\n{lname} 정치첩보 스릴러 대화문 · 5부 × 15화 · 화당 150턴 · 2019~2026\n\n' + body + '\n\n# 부록: 공통 집필 가이드\n\n' + guide
    mdp = OUT / f'.{fname}.md'
    mdp.write_text(md_all)
    subprocess.run(['pandoc', str(mdp), '-o', str(OUT / f'{fname}_기획서.docx')], check=True)
    mdp.unlink()

for args in LANGS:
    build(*args)
    print('built', args[3])

json.dump(JOBS, open(str(OUT / 'jobs.json'),'w'), ensure_ascii=False)
