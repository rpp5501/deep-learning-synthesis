"""Produce the compact reading edition from the verified public builds."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from html import escape
from pathlib import Path

import pymupdf as pdf

from scripts.build import OUT, ROOT, contents
from scripts.references import (BOOKS, EXERCISES, LABS, NAMES, RECALL, REPO, STARTS,
                                public_url, reading_map, source_items)

EXPERIMENT = """<details class="experiment"><summary>Try it · Change the last measurement</summary>
<p>Leave the scores fixed. Predict the three answers before moving the slider.</p>
<label for="last">Last value <strong id="value">6</strong></label>
<input id="last" type="range" min="0" max="16" value="6" step="1">
<output for="last" id="reads" aria-live="polite">Copier 4 · Mean 4 · Attention 4</output>
<script>
const last = document.getElementById('last');
function updateRead() {
  const x = Number(last.value);
  document.getElementById('value').textContent = x;
  document.getElementById('reads').textContent =
    'Copier 4 · Mean ' + ((6+x)/3).toFixed(2) + ' · Attention ' + ((8+2*x)/5).toFixed(2);
}
last.addEventListener('input',updateRead);
updateRead();
</script></details>"""


COOLING = """<details class="experiment"><summary>Try it · Cool the same head twice</summary>
<p>Which read will move as the temperature falls? Compare the two value columns.</p>
<label for="tau">Temperature <strong id="heat">1.00</strong></label>
<input id="tau" type="range" min="0.25" max="2" step="0.05" value="1">
<output for="tau" id="effect" aria-live="polite"></output>
<script>
const tau = document.getElementById('tau');
function compareReads() {
  const t = Number(tau.value);
  const a = 1 / (2 + 2 ** (-1/t));
  document.getElementById('heat').textContent = t.toFixed(2);
  document.getElementById('effect').textContent =
    'Each outer weight ' + a.toFixed(3) + ' · Last value 6 gives 4.000 · Last value 9 gives ' +
    (4 + 3*a).toFixed(3);
}
tau.addEventListener('input', compareReads);
compareReads();
</script></details>"""


SCALING = """<details class="experiment"><summary>Try it · Double the input</summary>
<p>Will both residual coordinates scale together? Watch the weight on the first record in head two.</p>
<label for="scale-x">Input multiplier <strong id="multiple">1.00</strong></label>
<input id="scale-x" type="range" min="0" max="2" step="0.05" value="1">
<output id="residuals" for="scale-x" aria-live="polite"></output>
<script>
const scaleX = document.getElementById('scale-x');
function compareResiduals() {
  const s = Number(scaleX.value);
  const mass = 2 ** (s*s);
  const weight = 1 / (1+2*mass);
  const second = s * (1+7*mass) * weight;
  const pair = (a,b) => '(' + a.toFixed(3) + ', ' + b.toFixed(3) + ')';
  document.getElementById('multiple').textContent = s.toFixed(2);
  document.getElementById('residuals').textContent =
    'Frozen ' + pair(2*s,7*s) + ' · Recomputed ' + pair(5*s-second,4*s+second) +
    ' · First weight ' + weight.toFixed(3);
}
scaleX.addEventListener('input', compareResiduals);
compareResiduals();
</script></details>"""


FORK = """<details class="experiment"><summary>Try it · Move the first fork</summary>
<p>Keep the second choices fixed. Where do AA and BA exchange places?</p>
<label for="fork">Probability of A first <strong id="first-a">0.60</strong></label>
<input id="fork" type="range" min="0" max="100" value="60" step="1">
<output id="leaves" for="fork" aria-live="polite"></output>
<script>
const fork = document.getElementById('fork');
function moveFork() {
  const n = Number(fork.value);
  const paths = {AA:55*n, AB:45*n, BA:90*(100-n), BB:10*(100-n)};
  const greedy = n >= 50 ? 'AA' : 'BA';
  const best = paths.AA > paths.BA ? 'AA' : 'BA';
  document.getElementById('first-a').textContent = (n/100).toFixed(2);
  document.getElementById('leaves').textContent =
    Object.entries(paths).map(([key,v]) => key+' '+(v/10000).toFixed(4)).join(' · ') +
    ' — Greedy ' + greedy + (n === 50 ? ' (tie broken toward A)' : '') + ' · Best ' + best;
}
fork.addEventListener('input', moveFork);
moveFork();
</script></details>"""


PACKET = """<details class="experiment"><summary>Try it · Move the packet boundary</summary>
<p>Keep four inputs. Predict which keys the first new query can read.</p>
<label for="prefixLength">Saved positions <strong id="savedCount">2</strong></label>
<input id="prefixLength" type="range" min="0" max="3" value="2" step="1">
<output id="packetRows" for="prefixLength" aria-live="polite"></output>
<script>
const prefixLength = document.getElementById('prefixLength');
function showPacket() {
  const p = Number(prefixLength.value);
  document.getElementById('savedCount').textContent = p;
  const out = document.getElementById('packetRows');
  out.replaceChildren();
  for (let i = 0; i < 4-p; i++) {
    const row = document.createElement('p');
    const keys = [0,1,2,3];
    row.textContent = 'Query ' + (p+i) + ' · Correct keys ' + keys.slice(0,p+i+1).join(', ')
      + ' · Upper-left keys ' + keys.slice(0,i+1).join(', ');
    out.append(row);
  }
  out.append('Missing pairs ' + p*(4-p) + ' · Cache before append ' + 256*p + ' bytes');
}
prefixLength.addEventListener('input', showPacket);
showPacket();
</script></details>"""


ROUTE = """<details class="experiment"><summary>Try it · Exchange the slips</summary>
<p>Keep the scores fixed. Which letter will come back with a different number?</p>
<label>Arrival <select id="arrival"><option value="abcd">a b c d</option>
<option value="cbad">c b a d</option></select></label>
<label>Policy <select id="policy"><option value="drop">Drop</option>
<option value="retry">Retry</option><option value="all">No limit</option></select></label>
<output id="dispatch" for="arrival policy" aria-live="polite"></output>
<script>
(() => {
  const arrival = document.getElementById('arrival'), policy = document.getElementById('policy');
  function route() {
    const x = {a:2,b:4,c:6,d:9}, order = [...arrival.value];
    const a = order.filter(id => x[id] <= 7), b = order.filter(id => x[id] > 7);
    const waiting = policy.value === 'all' ? [] : a.splice(2);
    if (policy.value === 'retry') b.push(...waiting.splice(0,2-b.length));
    const results = Object.keys(x).map(id => id+' = '+x[id]*(a.includes(id)?2:b.includes(id)?3:1));
    document.getElementById('dispatch').textContent =
      'A takes '+a.join(', ')+'. B takes '+b.join(', ')+'. Bypass: '+(waiting.join(', ')||'none')+
      '. In letter order: '+results.join(', ')+'.';
  }
  arrival.addEventListener('change',route);
  policy.addEventListener('change',route);
  route();
})();
</script></details>"""


BUOY = """<details class="experiment"><summary>Try it · Change the tide record</summary>
<p>Keep the keys fixed. Which reader can detect the change at query one?</p>
<label for="tide">Change to the first reading <strong id="delta">0</strong></label>
<input id="tide" type="range" min="-2" max="2" value="0" step="1">
<output id="transmission" for="tide" aria-live="polite"></output>
<script>
function changeTide() {
  const d = Number(document.getElementById('tide').value);
  const v = [2+d, 4-2*d, 6+d];
  const k = [0, Math.log(2), Math.log(4)];
  function read(weights) {
    const total = weights.reduce((s,w,i) => s+w*v[i], 0);
    return (total/weights.reduce((s,w) => s+w, 0)).toFixed(3);
  }
  document.getElementById('delta').textContent = d;
  document.getElementById('transmission').textContent =
    'Readings '+v.join(', ')+' · Degree one '+read(k.map(x => 1+x))
    +' · Exponential '+read(k.map(Math.exp));
}
document.getElementById('tide').addEventListener('input', changeTide);
changeTide();
</script></details>"""


SEATS = """<details class="experiment"><summary>Try it · Move both copies of go</summary>
<p>Read values 0 and 1. Which move will change the second weight?</p>
<label for="origin">First seat <strong id="seat">0</strong></label>
<input id="origin" type="range" min="0" max="6" value="0" step="1">
<output id="moved" for="origin" aria-live="polite"></output>
<script>
function shiftSeats() {
  const m = Number(document.getElementById('origin').value);
  const rows = [[2,0],[1,1],[0,0],[1,-1]];
  const [x,y] = rows[m%4], [u,v] = rows[(m+1)%4];
  const earlier = x*u+y*v, later = u*u+v*v;
  const weight = gap => (1/(1+Math.exp(-gap))).toFixed(3);
  document.getElementById('seat').textContent = m;
  document.getElementById('moved').textContent =
    'Seats '+m+' and '+(m+1)+' · Additive scores ('+earlier+', '+later+') · Second weight '
    + weight(later-earlier)+' · Rotary '+weight(1)+' · Linear penalty '+weight(0.5);
}
document.getElementById('origin').addEventListener('input', shiftSeats);
shiftSeats();
</script></details>"""


def note(r):
    return (f'{NAMES[r["source"]]} {r["printed_page"]} (PDF {r["pdf_page"]})'
            f' · {r["locator"]}')


def cards():
    rows = [line.split('|') for line in (ROOT/'knowledge/compact-notes.txt').read_text('utf8').splitlines()]
    if [row[0] for row in rows] != list(contents('book')):
        raise ValueError('Expected a prompt for each section in reading order')
    return {k: (title, q, answer) for k, title, q, answer in rows}


def drive_sources(path=ROOT/'private/drive-sources.json'):
    """Optional private file IDs. Never include these in the public tree."""
    if not path.exists():
        return {}
    ids = json.loads(path.read_text('utf8'))
    if set(ids) != set(BOOKS) or any(not isinstance(id, str) or
                                    not re.fullmatch(r'[\w-]{10,}', id) for id in ids.values()):
        raise ValueError('Expected a Drive file ID for every pinned book and correction sheet')
    return ids


def source_url(r, ids):
    """The viewer may ignore PDF fragments; retain the physical page in the note."""
    if r['source'] not in ids:
        return public_url(r)
    page = int(r['pdf_page'])
    if not 1 <= page <= BOOKS[r['source']]['pages']:
        raise ValueError('Source page outside pinned edition')
    return f"https://drive.google.com/file/d/{ids[r['source']]}/view#page={page}"


def source_note(r, ids):
    link = f'<a href="{escape(source_url(r, ids))}" target="_blank" rel="noopener">{escape(note(r))}</a>'
    if r['source'] in ids:
        direct = f"https://drive.google.com/uc?export=view&id={ids[r['source']]}#page={int(r['pdf_page'])}"
        link += f' · <a href="{escape(direct)}" target="_blank" rel="noopener">Try PDF view</a>'
    return f'<p>{link}<br>{escape(r["check"])}</p>'


def edition(ids=None):
    ids = drive_sources() if ids is None else ids
    lessons = reading_map()
    prompts = cards()
    pages = contents('book')
    source = (OUT/'book.html').read_text('utf8')
    style = (ROOT/'config/compact.css').read_text('utf8')
    source = source.replace('</head>', f'<style>{style}</style></head>')
    source = source.replace('<p>• ', '<p class="point">• ')
    source = source.replace('<p><em>', '<p class="credit"><em>')
    source = source.replace('as on the preceding page', 'as in the LSTM derivation')
    source = source.replace('<a href="#contents">Contents</a> &middot; ',
                            '<a href="#contents">Contents · </a>')
    sections = re.findall(r'<article id="p\d+">.*?</article>', source, re.S)
    for tag, block in zip(pages, sections, strict=True):
        key = tag.partition('-')[0]
        extra = ''
        links = []
        if key in lessons:
            rows = lessons[key]
            notes = ''.join(source_note(r, ids) for r in rows)
            if ids:
                notes = ('<p class="source-hint">If Drive opens the first page, use its page control '
                         'and the PDF page number below. PDF view may download the original.</p>' + notes)
            extra = f'<details class="notes"><summary>Sources and checks</summary>{notes}</details>'
            links.extend(source_items(rows, set(), resolve=lambda r: source_url(r, ids)))
        if tag == STARTS[0]:
            extra = EXPERIMENT + extra
        if tag == "ATTENTION/09-2":
            extra = COOLING + extra
        if tag == "BLOCKS/12-2":
            extra = SCALING + extra
        if tag == "PREDICTIONS/04-2":
            extra = FORK + extra
        if tag == "DECODER/06":
            extra = PACKET + extra
        if tag == "STABILITY/02":
            extra = SEATS + extra
        if tag == "ROUTING/03":
            extra = ROUTE + extra
        if tag == "INFERENCE/SOLUTIONS":
            extra = BUOY + extra
        for i, pair in enumerate(EXERCISES[:-1]):
            if tag in pair:
                links.append((f'Lab {i+1:02}', REPO+'notebooks/'+LABS[i]+'.ipynb'))
        title, question, answer = map(escape, prompts[tag])
        if tag != 'INTRODUCTION':
            extra = (f'<aside><strong>{title}</strong><p>{question}</p>'
                     f'<details><summary>Check your reasoning</summary>{answer}</details></aside>') + extra
        new = block.replace('<footer>', extra+'<footer>')
        new = new.replace('</footer>', ''.join(
            f' · <a href="{escape(url)}" target="_blank" rel="noopener"'
            + (f' title="PDF page {escape(url.rsplit("#page=", 1)[1])}"' if '#page=' in url else '')
            + f'>{escape(label)}</a>' for label, url in links)+'</footer>')
        if (tag in STARTS or tag.startswith(('PREDICTIONS/0', 'DECODER/0', 'STABILITY/', 'INFERENCE/', 'ROUTING/'))
                or tag in {'PREDICTIONS/RECALL', 'DECODER/RECALL'}
                or tag in {'BLOCKS/11', 'BLOCKS/12', 'BLOCKS/12-2', 'BLOCKS/12-3'}
                or any(tag == pair[1] for pair in EXERCISES) or tag == next(iter(RECALL))):
            new = new.replace('<article ', '<article class="separate" ')
        source = source.replace(block, new)
    controls = (ROOT/'config/compact.js').read_text('utf8')
    return source.replace('</body>', '<script>'+controls+'</script></body>')


def print_pdf(path):
    browser = os.environ.get('BOOK_BROWSER') or next(
        (exe for name in ['chromium', 'google-chrome', 'chrome', 'msedge',
                           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
         if (exe := shutil.which(name))), None)
    if not browser:
        raise RuntimeError('Set BOOK_BROWSER to a Chromium browser executable.')
    draft = OUT/'compact.draft.pdf'
    draft.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT, ignore_cleanup_errors=True) as profile:
        command = [browser, '--headless=new', '--disable-gpu', '--no-first-run',
                   '--disable-background-networking', '--user-data-dir='+profile,
                   '--no-pdf-header-footer', '--print-to-pdf='+str(draft), path.as_uri()]
        subprocess.run(command, check=True, timeout=35,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return draft


INK = (.08, .19, .25)
TEAL = (0, .38, .36)
RUST = (.54, .26, .13)


def margin(page, notes):
    """Leave room for a pencil below the prompts and for PDF comments beside them."""
    x, y = 548, 50
    page.draw_line((522, 40), (522, 677), color=(.69,.78,.76), width=.6)
    for tag, (title, question, answer) in notes:
        page.insert_text((x, y), tag, fontsize=8, fontname='hebo', color=TEAL)
        marker = page.add_text_annot((670, y-12), question+'\n\n'+answer, icon='Comment')
        marker.set_colors(stroke=(.97, .78, .48))
        marker.set_info(title='Study prompt', subject=title)
        marker.update()
        y += 10
        for text, font, size, color in [(title,'tibo',12,INK), (question,'tiro',10.5,INK),
                                        ('CHECK YOUR REASONING','hebo',7.6,RUST),
                                        (answer,'tiro',10.5,INK)]:
            space = page.insert_textbox((x, y, 692, y+125), text, fontsize=size, fontname=font,
                                        lineheight=1.22, color=color)
            if space < 0:
                raise ValueError(f'Overlong margin text on {tag}')
            y += 125-space+7
        y += 14
    if y > 621:
        raise ValueError(f'Margin overflow on {page.number+1}')
    page.insert_text((x, y), 'YOUR NOTES', fontsize=7.6, fontname='hebo', color=TEAL)
    while y < 653:
        y += 21
        page.draw_line((x,y),(692,y),color=(.76,.82,.82),width=.45)


def assemble(draft):
    entries = list(contents('book').items())
    prompts = cards()
    recall_key = 'p'+str(contents('book')['RECALL/01'][0])
    with pdf.open(draft) as raw, pdf.open(OUT/'book.pdf') as standard, pdf.open() as book:
        starts = {}
        toc = []
        targets = {}
        headings = {}
        for page in raw:
            for block in page.get_text('dict',flags=pdf.TEXTFLAGS_TEXT)['blocks']:
                for line in block['lines']:
                    for span in line['spans']:
                        if span['text'] in prompts and abs(span['size']-8) < .1:
                            headings[span['text']] = (page.number, pdf.Rect(span['bbox']))
        if list(headings) != list(prompts):
            raise ValueError('Missing or out-of-order section headings')
        for i, (tag, (_, title)) in enumerate(entries,1):
            n, box = headings[tag]
            starts.setdefault(n,[]).append((tag, prompts[tag]))
            position = pdf.Point(0,max(0,box.y0-32))
            targets[f'p{i}'] = (n,position)
            toc.append([1,title,n+1,position.y])
        for _ in raw:
            book.new_page(width=720,height=720)
        notes = starts[0]
        for n, page in enumerate(book):
            source = raw if n else standard
            page.show_pdf_page(pdf.Rect(0,0,540,720),source,n)
            if n in starts:
                notes = starts[n]
            else:
                tag = notes[-1][0]
                notes = [(tag, ('Continue the argument', 'Which assumption is the next step using?',
                         'Cover the last line and derive it from the preceding one. Mark the first equality you cannot justify.'))]
            margin(page, notes)
            for link in source[n].get_links():
                dest = {'from':link['from']}
                if link['kind'] == pdf.LINK_URI and link['uri'].startswith('https://'):
                    dest.update(kind=pdf.LINK_URI,uri=link['uri'])
                else:
                    key = link.get('nameddest') if n else 'p'+str(link['page']+1)
                    target, point = targets[key]
                    dest.update(kind=pdf.LINK_GOTO,page=target,to=point)
                page.insert_link(dest)
            if n:
                page.insert_text((43,26),'DEEP LEARNING     /     VOL. II',fontname='hebo',
                                 fontsize=8,color=TEAL)
                page.insert_text((480,26),f'{n+1:02}',fontname='hebo',fontsize=8,color=TEAL)
            for x, label, key in [(548,'First lesson','p2'),(622,'Recall sheets',recall_key)]:
                page.insert_text((x,699), label, fontname='hebo',fontsize=8.5,color=TEAL)
                target,point = targets[key]
                page.insert_link({'kind':pdf.LINK_GOTO,'page':target,'to':point,
                                  'from':pdf.Rect(x,688,x+62,704)})
        book.set_toc(toc)
        for questions, solutions in EXERCISES:
            numbers = dict(entries)
            if targets['p'+str(numbers[questions][0])][0] >= targets['p'+str(numbers[solutions][0])][0]:
                raise ValueError('Solutions must start after questions')
        if len(raw) >= len(standard):
            raise ValueError('Check the paper size and print stylesheet')
        book.set_metadata({'title':'From memory to attention | Compact annotated edition'})
        book.save(OUT/'Attention-annotated.pdf',garbage=4,deflate=True)
        print(len(book), 'pages,', len(toc),'bookmarks')


def verify(folder, ids=None):
    from scripts.check_navigation import Navigation
    ids = drive_sources() if ids is None else ids
    html = Navigation()
    source = (folder/'Attention-interactive.html').read_text('utf8')
    html.feed(source)
    html.close()
    if any(not (url.startswith('https://') or
                (url.startswith('#') and url[1:] in html.ids)) for url in html.links):
        raise ValueError('Invalid HTML link')
    mapped = set()
    lessons = reading_map()
    for tag, block in zip(contents('book'), re.findall(r'<article\b.*?</article>', source, re.S), strict=True):
        rows = lessons.get(tag.partition('-')[0], [])
        expected = {source_url(r, ids) for r in rows}
        footer = Navigation()
        footer.feed(re.search(r'<footer>.*?</footer>', block, re.S).group())
        if expected - set(footer.links):
            raise ValueError(f'Missing exact source target in {tag}')
        if ids and any(public_url(r) in footer.links for r in rows if r['source'] in ids):
            raise ValueError(f'Public textbook target in private footer {tag}')
        mapped.update(expected)
    with pdf.open(folder/'Attention-annotated.pdf') as doc:
        if [r[1] for r in doc.get_toc()] != [title for _, title in contents('book').values()]:
            raise ValueError('Missing or out-of-order bookmarks')
        count = 0
        uris = set()
        for page in doc:
            if not page.first_annot or not page.get_links():
                raise ValueError(f'Missing margin or links on page {page.number+1}')
            for link in page.get_links():
                count += 1
                if link['kind'] == pdf.LINK_GOTO and 0 <= link['page'] < len(doc):
                    continue
                if link['kind'] == pdf.LINK_URI and link['uri'].startswith('https://'):
                    uris.add(link['uri'])
                    continue
                raise ValueError(f'Unexpected link on page {page.number+1}')
        if mapped - uris:
            raise ValueError('Missing exact source targets in annotated PDF')
        print(count, 'PDF links and', len(html.links), 'HTML links checked;', len(mapped), 'distinct source targets')


if __name__ == '__main__':
    path = OUT/'Attention-interactive.html'
    path.write_text(edition(), encoding='utf8', newline='\n')
    assemble(print_pdf(path))
    verify(OUT)
