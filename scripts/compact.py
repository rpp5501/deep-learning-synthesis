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

from figures.widgets import BUOY, COOLING, EXPERIMENT, FORK, PACKET, ROUTE, SCALING, SEATS
from scripts.build import OUT, ROOT, contents
from scripts.references import (BOOKS, Copy, EXERCISES, LABS, NAMES, RECALL, REPO, STARTS,
                                public_url, reading_map, source_items)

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


def local_folders(ids):
    """Address the reader's own PDFs. A browser opens these at the cited page. Drive does not.

    private/local-sources.txt may hold another folder URI when building elsewhere.
    """
    other = ROOT/'private/local-sources.txt'
    folder = other.read_text('utf8').strip() if other.exists() else (ROOT/'sources').as_uri()
    if not folder.startswith('file:///'):
        raise ValueError('Expected a file:/// folder in private/local-sources.txt')
    return {key: folder.rstrip('/')+'/'+BOOKS[key]['filename']
            for key in ids if other.exists() or (ROOT/'sources'/BOOKS[key]['filename']).exists()}


def reading_copies(ids):
    return {ids[key]: {'name': NAMES[key], 'file': file} for key, file in local_folders(ids).items()}


def private_credits(source, ids):
    """Send the page numbers in the source notes to the reader's own copies."""
    def swap(m):
        key, page = m[2], m[3]
        url = f'https://drive.google.com/file/d/{ids[key]}/view#page={page}' if key in ids else m[1]
        return f'<a class="source-ref" href="{url}" target="_blank" rel="noopener" data-source="{key}" data-page="{page}"'
    return re.sub(r'<a class="source-ref" href="([^"]+)" data-source="([\w-]+)" data-page="(\d+)"', swap, source)


def source_url(r, ids):
    """The viewer may ignore PDF fragments; retain the physical page in the note."""
    if r['source'] not in ids:
        return public_url(r)
    page = int(r['pdf_page'])
    if not 1 <= page <= BOOKS[r['source']]['pages']:
        raise ValueError('Source page outside pinned edition')
    return f"https://drive.google.com/file/d/{ids[r['source']]}/view#page={page}"


def own_copy(ids):
    """Resolve a source for the private PDF, which must show the page Drive will not open."""
    folders = local_folders(ids)

    def resolve(r):
        if r['source'] not in ids:
            return public_url(r)
        local = folders.get(r['source'])
        return Copy(source_url(r, ids), r['pdf_page'], local and f"{local}#page={r['pdf_page']}")
    return resolve


def source_note(r, ids):
    link = f'<a href="{escape(source_url(r, ids))}" target="_blank" rel="noopener">{escape(note(r))}</a>'
    return f'<p>{link}<br>{escape(r["check"])}</p>'


def page_sources(blocks, lessons):
    """Give each page the passages its own source note cites. Its lesson's first page keeps the rest."""
    def key(r):
        return r['source'], r['pdf_page']
    cited = {tag: set(re.findall(r'data-source="([\w-]+)" data-page="(\d+)"', block))
             for tag, block in blocks.items()}
    result = {}
    for tag in blocks:
        lesson = tag.partition('-')[0]
        others = set().union(*(cited[t] for t in blocks if t != tag and t.partition('-')[0] == lesson))
        result[tag] = [r for r in lessons.get(lesson, ())
                       if key(r) in cited[tag] or (tag == lesson and key(r) not in others)]
    return result


def edition(ids=None):
    ids = drive_sources() if ids is None else ids
    lessons = reading_map()
    prompts = cards()
    pages = contents('book')
    source = (OUT/'book.html').read_text('utf8')
    style = (ROOT/'config/compact.css').read_text('utf8')
    source = source.replace('</head>', f'<style>{style}</style></head>')
    source = private_credits(source, ids)
    if ids:
        copies = json.dumps(reading_copies(ids)).replace('<', '\\u003c')
        source = source.replace('</main>', '</main><script type="application/json" '
                                f'id="reading-copies">{copies}</script>')
    source = source.replace('<p><em>', '<p class="credit"><em>')
    source = source.replace('as on the preceding page', 'as in the LSTM derivation')
    sections = re.findall(r'<article id="p\d+">.*?</article>', source, re.S)
    blocks = dict(zip(pages, sections, strict=True))
    passages = page_sources(blocks, lessons)
    for tag, block in blocks.items():
        extra = ''
        links = []
        rows = passages[tag]
        if rows:
            notes = ''.join(source_note(r, ids) for r in rows)
            if ids:
                notes = ('<p class="source-hint">Drive opens a book at page 1. '
                         'Enter the PDF page number there.</p>' + notes)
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
    source = re.sub(r'<a href="#contents">Contents</a>(?: (?:&middot;|·) )?', r'<span class="to-contents">\g<0></span>', source)
    controls = (ROOT/'config/compact.js').read_text('utf8')
    return source.replace('</body>', '<script>(() => {\n'+controls+'})();</script></body>')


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
        names = raw.resolve_names()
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
                    if key not in targets:  # An equation number or a reference to one.
                        spot = names[key]
                        targets[key] = spot['page'], pdf.Point(0, max(0, 720-spot['to'][1]-32))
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
    blocks = dict(zip(contents('book'), re.findall(r'<article\b.*?</article>', source, re.S), strict=True))
    passages = page_sources(blocks, lessons)
    for tag, block in blocks.items():
        rows = passages[tag]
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
