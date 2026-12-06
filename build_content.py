"""Rebuild rendered chapter HTML in content.json from editable content.md."""
import html, json, re
from pathlib import Path


def inline(text):
    text = html.escape(text.strip(), quote=False)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1 ↗</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    return re.sub(r'`(.+?)`', r'<code>\1</code>', text)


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


def main():
    path = Path('content.json'); data = json.loads(path.read_text())
    source = Path('content.md').read_text()
    chunks = re.split(r'(?=^## \*\*\d+\.)', source, flags=re.M)
    chapters = []
    for chunk in chunks:
        match = re.match(r'^## \*\*(\d+)\.\s*(.*?)\*\*\s*\n(.*)$', chunk, re.S)
        if not match:
            continue
        number, title, body = int(match.group(1)), match.group(2).strip(), match.group(3).strip()
        searchable = re.sub(r'[#*`|\[\]()>]', ' ', body)
        searchable = re.sub(r'https?://\S+', ' ', searchable)
        chapters.append({'n': number, 'id': f'r-{number}', 'title': title, 'body': [], 'search': searchable, 'html': render(body)})
    if len(chapters) != 21:
        raise SystemExit(f'Expected 21 chapters, got {len(chapters)}')
    data['chapters'] = chapters
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

if __name__ == '__main__':
    main()
