"""Parse legacy product page text (ID + EN crawl) into structured product data.

Usage: python3 -I scripts/parse-legacy-products.py <migration/content dir> <products-en.json> <out.json>
"""
import json, re, sys

CONTENT, EN_FILE, OUT = sys.argv[1:4]
en_raw = json.load(open(EN_FILE))

VARIANT = re.compile(r'\n\n([^\n]+?)\n\nType\n\n(\w+)\n\n(?:PH\n\n([0-9.]+ ?\+?)\n\n)?Size\n\n([0-9.,]+ ?(?:ml|L))')

def body(text):
    i = text.find('# THE CELEBRATION OF LIFE')
    text = text[i + 25:] if i >= 0 else text
    j = text.rfind('\nLinks\nHome\n')
    return text[:j] if j >= 0 else text

def variants(text):
    return [{'description': d.strip(), 'type': ty, 'ph': (ph or '').replace(' ', '') or None, 'size': sz.replace(' ', ' ')}
            for d, ty, ph, sz in VARIANT.findall('\n\n' + text)]

def why(text):
    m = re.search(r'BETTER DRINKING WATER\n[^\n]+\n(.+)$', text, re.S)
    if not m: return None, []
    block = m.group(1).strip()
    benefits = []
    if 'MANFAAT' in block:
        block, ben = block.split('MANFAAT', 1)
        benefits = [b.strip() for b in ben.strip().split('\n') if b.strip()]
    lines = [l.strip() for l in block.strip().split('\n') if l.strip()]
    return {'heading': lines[0], 'paragraphs': lines[1:]}, benefits

products = []
for slug, theme in [('cheers-alkaline', 'alkaline'), ('cheers-natural', 'natural'), ('cheers-galon', 'galon')]:
    d = json.load(open(f'{CONTENT}/product__{slug}.json'))
    id_text = body(d['id']['text']); en_text = body(en_raw[slug]['text'])
    w_id, b_id = why(id_text); w_en, b_en = why(en_text)
    v_id, v_en = variants(id_text), variants(en_text)
    for a, b in zip(v_id, v_en): a['descriptionEn'] = b['description']
    products.append({
        'slug': slug, 'theme': theme, 'name': d['id']['h1'][0].title() if d['id']['h1'] else slug,
        'seo': {'id': {'title': d['id']['title'], 'description': d['id']['description']},
                'en': {'title': en_raw[slug]['title'], 'description': en_raw[slug]['description']}},
        'variants': v_id,
        'why': {'id': w_id, 'en': w_en if w_en and w_en != w_id else None},
        'benefits': {'id': b_id, 'en': b_en if b_en != b_id else None},
        'legacyImages': [i['src'] for i in d['id']['images'] if 'storage' in i['src'] or 'product' in i['src'].lower()],
    })
json.dump(products, open(OUT, 'w'), ensure_ascii=False, indent=1)
for p in products:
    print(p['slug'], len(p['variants']), 'variants |', p['why']['id']['heading'] if p['why']['id'] else None, '| benefits', len(p['benefits']['id']), '| EN why:', bool(p['why']['en']), '| imgs', len(p['legacyImages']))
