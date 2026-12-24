"""Run python3 build.py after changing collection.json. Commit the generated pages."""
import json
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parent
book = json.loads((root / 'collection.json').read_text())
drinks = book['drinks']
pages = {
    'library': ('SV Cocktails', 'The house collection', ''),
    'christmas': ('Christmas Night', 'December 25, 2026', 'christmas/2026/'),
    'nye': ('New Year’s Eve', 'December 31, 2026', 'nye/2026/'),
    'wedding': ('Camila & Samuel', 'March 10, 2026', 'wedding/'),
}

def card(key, page, number):
    d = drinks[key]
    name = d.get('alias', d['name']) if page == 'wedding' else d['name']
    alias = d.get('alias','') if page == 'library' else ''
    if alias:
        name += ' · ' + alias
    steps = ''.join(f'<li>{escape(s)}</li>' for s in d['steps'])
    if d.get('source', '').startswith('https://'):
        steps += f'<li><a href="{escape(d["source"])}">{escape(d["credit"])}</a></li>'
    return f"""<details>
    <summary><span>{number:02}</span><strong>{escape(name)}</strong>
    <em>{escape(d['notes'])}</em></summary>
    <ul>{steps}</ul>
    </details>"""

for page, (title, date, path) in pages.items():
    library = page == 'library'
    prefix = '../' * path.count('/') or './'
    if library:
        keys = sorted((k for k, d in drinks.items() if d.get('library', True)),
                      key=lambda k: drinks[k]['name'])
    else:
        selected = book['menus'][page]
        if selected is not None:
            if not isinstance(selected, list) or not (1 if page == 'christmas' else 3) <= len(selected) <= 5:
                raise ValueError(f'{page} has an invalid menu size')
            if len(set(selected)) != len(selected) or not set(selected) <= drinks.keys():
                raise ValueError(f'{page} has duplicate or unknown drinks')
        keys = selected or []
    prompt = 'Tap a drink for the recipe · Serves one' if keys else 'The menu is still in the works.'
    cards = '\n'.join(card(k, page, i) for i, k in enumerate(keys, 1))
    links = {'Christmas': 'christmas/2026/', 'New Year’s Eve': 'nye/2026/', 'Wedding': 'wedding/'}
    nav = ''.join(f'<a href="{prefix}{url}">{label}</a>' for label,url in links.items()) if library else f'<a href="{prefix}">← All cocktails</a>'
    if page == 'wedding':
        nav += '<a href="https://tinyurl.com/camisamu">Original reception menu ↗</a>'
    search = """<input type="search" placeholder="Find a drink or ingredient" aria-label="Find a drink or ingredient">
    <p id="empty" hidden>No matches. Try another ingredient.</p>
    <script>
    const fold = s => s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[’']/g,'');
    document.querySelector('input').oninput = e => {
      const query = fold(e.target.value.trim());
      let count = 0;
      for (const item of document.querySelectorAll('details')) {
        item.hidden = !fold(item.textContent).includes(query);
        if (!item.hidden) count++;
      }
      document.getElementById('empty').hidden = count !== 0;
    };
    </script>""" if library else ''
    archive = '<a href="april-2026.html">April 2026 menu &amp; bottle list ↗</a>' if library else ''
    folder = root / path
    folder.mkdir(exist_ok=True, parents=True)
    (folder / 'index.html').write_text(f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title) if library else escape(title) + ' · SV Cocktails'}</title>
<link rel="stylesheet" href="{prefix}bar.css">
</head><body class="{page}">
<nav>{nav}</nav>
<header>
<svg viewBox="0 0 120 84" width="94" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
<path d="M23 19H97L60 53Z M60 53V77M41 77H79M35 30H85M48 38L82 3"/>
<ellipse cx="59" cy="28" rx="7" ry="5" fill="currentColor" transform="rotate(-38 59 28)"/>
<path d="M16 35Q16 48 7 48Q16 48 16 61Q16 48 25 48Q16 48 16 35M98 40Q98 57 85 57Q98 57 98 74Q98 57 111 57Q98 57 98 40"/>
</svg>
<p>{'' if library else 'SV Cocktails · '}{date}</p><h1>{escape(title)}</h1>
<div>{prompt}</div>
</header>
<main>
{search}
{cards}
</main>
<footer>{archive}<p>SV Cocktails</p></footer>
</body></html>
""")
