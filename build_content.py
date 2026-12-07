"""Rebuild chapter HTML and the searchable prompt library from editable content.md."""
import html, json, re
from pathlib import Path

PROMPT_CATEGORIES = {
    "fakty": "Research", "przypuszczeń": "Research", "problem": "Pomysł i krytyka",
    "sceptyczny": "Pomysł i krytyka", "adwokat": "Pomysł i krytyka",
    "wywiadu": "Rozmowy z klientami", "trening rozmowy": "Rozmowy z klientami",
    "najtańszy eksperyment": "Walidacja", "48": "Walidacja",
    "mvp": "MVP i prototypowanie", "brief aplikacji": "MVP i prototypowanie",
    "zbuduj aplikację": "MVP i prototypowanie", "otwierający": "MVP i prototypowanie",
    "research": "Research", "landing page": "Marketing i sprzedaż", "pitch deck": "Prezentacje",
    "pitch": "Prezentacje", "dane i api": "API i dane", "zintegruj api": "API i dane",
    "bezpieczeństwa": "Bezpieczeństwo", "pierwsi użytkownicy": "Marketing i sprzedaż",
    "pierwsza sprzedaż": "Marketing i sprzedaż", "klienta": "Marketing i sprzedaż",
    "komunikacji": "Marketing i sprzedaż", "spotkania": "Organizacja pracy",
    "wywiadów": "Organizacja pracy", "zadaniami": "Organizacja pracy",
}
PROMPT_WHEN = {
    "oddziel fakty": "Gdy chcesz sprawdzić, co w odpowiedzi modelu jest faktem, a co hipotezą.",
    "analiza problemu": "Na początku pracy nad pomysłem, zanim wybierzesz rozwiązanie.",
    "sceptyczny inwestor": "Gdy potrzebujesz znaleźć ryzyka i szybko je przetestować.",
    "przygotowanie wywiadu": "Przed rozmową z osobą, która może doświadczać problemu.",
    "trening rozmowy": "Do ćwiczeń pytań; symulacja nie zastępuje badań z klientami.",
    "najtańszy eksperyment": "Gdy chcesz przetestować hipotezę w 48 godzin i małym budżetem.",
    "brief aplikacji": "Zanim przekażesz pomysł narzędziu lub programiście.",
    "zbuduj aplikację": "Gdy masz już zakres MVP i chcesz przygotować prototyp.",
    "research rynku": "Gdy porównujesz alternatywy i potrzebujesz aktualnych źródeł.",
    "landing page": "Do małego testu zainteresowania przed budową produktu.",
    "pitch deck": "Gdy przygotowujesz prezentację projektu dla odbiorców.",
    "znajdź dane": "Gdy szukasz oficjalnych danych lub API do prototypu.",
    "zintegruj api": "Gdy masz link do dokumentacji i opis integracji.",
    "bezpieczeństwa": "Przed pokazaniem aplikacji użytkownikom.",
    "pierwsi użytkownicy": "Gdy szukasz pierwszych rozmówców lub testerów.",
    "pierwsza sprzedaż": "Gdy planujesz pozyskać pierwszych płacących klientów.",
    "plan komunikacji": "Gdy chcesz publikować regularne, oparte na własnych obserwacjach treści.",
    "uporządkuj notatkę": "Po rozmowie lub spotkaniu, aby uporządkować ustalenia.",
    "analiza wywiadów": "Po zebraniu zanonimizowanych notatek z rozmów.",
    "zarządzanie zadaniami": "Gdy zamieniasz ustalenia zespołu w listę zadań.",
    "50 sposobów": "Do powtórzenia i samodzielnej oceny eksperymentu Marka Jankowskiego.",
}

def inline(text):
    images = []
    def stash_image(match):
        images.append((match.group(1), match.group(2)))
        return f'\x00IMG{len(images)-1}\x00'
    text = re.sub(r'!\[([^\]]*)\]\((assets/[A-Za-z0-9._/-]+)\)', stash_image, text.strip())
    text = html.escape(text, quote=False)
    def link(match):
        label, url = match.groups()
        if url.startswith('#'):
            return f'<a href="{html.escape(url, quote=True)}">{label}</a>'
        return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{label} ↗</a>'
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+|#[A-Za-z0-9_-]+)\)', link, text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    tick=chr(96)
    text = re.sub(tick+r'(.+?)'+tick, r'<code>\1</code>', text)
    for i, (alt, src) in enumerate(images):
        image = f'<figure class="chapter-illustration"><img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}"><figcaption>Opracowano na podstawie oryginalnego diagramu z prezentacji Canva, slajd 6.</figcaption></figure>'
        text = text.replace(f'\x00IMG{i}\x00', image)
    return text

def render(markdown):
    lines, out, i = markdown.splitlines(), [], 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = [v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{3,}:?', v) for v in row):
                    rows.append(row)
                i += 1
            if rows:
                out.append('<div class="table-scroll"><table><thead><tr>' + ''.join('<th>'+inline(v)+'</th>' for v in rows[0]) + '</tr></thead><tbody>')
                out.extend('<tr>' + ''.join('<td>'+inline(row[j] if j < len(row) else '')+'</td>' for j in range(len(rows[0]))) + '</tr>' for row in rows[1:])
                out.append('</tbody></table></div>')
            continue
        heading = re.match(r'^(#{1,6})\s+(.*)', line)
        if heading:
            level, title = len(heading.group(1)), heading.group(2).replace('**', '')
            out.append(f'<h{level}>{inline(title)}</h{level}>')
            i += 1
            continue
        if re.fullmatch(r'!\[[^\]]*\]\(assets/[A-Za-z0-9._/-]+\)', line):
            out.append(inline(line))
            i += 1
            continue
        if re.match(r'^[-*]\s|^\d+\.\s', line):
            ordered = bool(re.match(r'^\d+\.', line)); tag = 'ol' if ordered else 'ul'; out.append('<'+tag+'>')
            while i < len(lines) and re.match(r'^\s*(?:[-*]|\d+\.)\s', lines[i]):
                item = re.sub(r'^\s*(?:[-*]|\d+\.)\s', '', lines[i]).strip()
                out.append('<li>'+inline(item)+'</li>'); i += 1
            out.append('</'+tag+'>')
            continue
        paragraph = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^\s*(?:#{1,6}\s|\||[-*]\s|\d+\.\s)', lines[i]):
            paragraph.append(lines[i].strip()); i += 1
        out.append('<p>'+inline(' '.join(paragraph))+'</p>')
    rendered = ''.join(out)
    prompt = re.compile(r'(<h[34]>[^<]*(?:prompt|Prompt)[^<]*</h[34]>)(.*?)(?=<h[1-4]>|$)', re.S)
    def add_button(match):
        text = re.sub(r'<[^>]+>', ' ', match.group(2)); text = re.sub(r'\s+', ' ', text).strip()
        attr = html.escape(text, quote=True)
        return '<div class="prompt-copy">'+match.group(1)+match.group(2)+f'<button class="copy-button" data-copy="{attr}">Kopiuj prompt</button></div>'
    return prompt.sub(add_button, rendered)

def plain(text):
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'\1 — \2', text)
    text = re.sub(r'^\s*(?:#{1,6}\s+|[-*]\s+|\d+\.\s*)', '', text, flags=re.M)
    text = re.sub(r'[*_]', '', text).replace(chr(96), '')
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def prompt_category(title):
    t = title.lower()
    for word, category in PROMPT_CATEGORIES.items():
        if word in t:
            return category
    return "Organizacja pracy"

def extract_prompts(source):
    matches = list(re.finditer(r'^### \*\*(.*?)\*\*\s*$', source, flags=re.M))
    out = []
    for i, match in enumerate(matches):
        raw_title = match.group(1).strip()
        if "prompt" not in raw_title.lower() and "sceptyczny inwestor" not in raw_title.lower():
            continue
        end = matches[i+1].start() if i+1<len(matches) else len(source)
        next_chapter = re.search(r'^## \*\*\d+\.', source[match.end():end], flags=re.M)
        if next_chapter:
            end = match.end()+next_chapter.start()
        body = source[match.end():end].strip()
        if not body:
            continue
        title = re.sub(r'^(?:Prompt(?: z prezentacji)?|Dodatkowy prompt|Uniwersalny prompt|Prompt otwierający z prezentacji)\s*:\s*', '', raw_title, flags=re.I)
        title = re.sub(r'\s+', ' ', title)
        key = title.lower()
        when = next((v for k,v in PROMPT_WHEN.items() if k in key), "Dostosuj nawiasy do projektu, a wynik sprawdź z użytkownikami i w źródłach.")
        out.append({"category": prompt_category(title), "title": title[:1].upper()+title[1:], "description": when, "when": when, "text": plain(body), "source": "content.md"})
    return out

def main():
    path=Path('content.json'); data=json.loads(path.read_text()); source=Path('content.md').read_text()
    chunks=re.split(r'(?=^## \*\*\d+\.)',source,flags=re.M); chapters=[]
    for chunk in chunks:
        match=re.match(r'^## \*\*(\d+)\.\s*(.*?)\*\*\s*\n(.*)$',chunk,re.S)
        if not match: continue
        number,title,body=int(match.group(1)),match.group(2).strip(),match.group(3).strip()
        searchable=re.sub(r'[#*|\[\]()>]',' ',body).replace(chr(96),' ');searchable=re.sub(r'https?://\S+',' ',searchable)
        chapters.append({'n':number,'id':f'r-{number}','title':title,'body':[],'search':searchable,'html':render(body)})
    if len(chapters)!=21: raise SystemExit(f'Expected 21 chapters, got {len(chapters)}')
    data['chapters']=chapters
    existing=data.get('prompts',[]); known={p.get('text','').strip() for p in existing}
    for prompt in extract_prompts(source):
        if prompt['text'] not in known:
            existing.append(prompt);known.add(prompt['text'])
    data['prompts']=existing
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()
