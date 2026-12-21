import csv, re

rows = list(csv.DictReader(open('wairo-colors.csv', encoding='utf-8')))

seen = {}
lines = []
renamed = 0
for r in rows:
    base = re.sub(r'[^a-z0-9-]', '', r['romaji'].lower()).strip('-')
    if not base or base[0].isdigit():
        base = 'color-' + r['hex'].lstrip('#').lower()
    name = base
    if name in seen:
        seen[base] += 1
        name = f'{base}-{seen[base]}'
        renamed += 1
    else:
        seen[base] = 1
    lines.append(f'  --{name}: {r["hex"].lower()}; /* {r["name"]} */')

doc = '''/* Wa-iro (和色) palette: 630 traditional Japanese colors as CSS variables.
   Each variable holds the color's HEX value.
   Variable names are the romaji readings; when two colors share a reading,
   the later ones get a numeric suffix (for example --aka and --aka-2).
   Generated from wairo-colors.csv by build_css.py. */
:root {
''' + '\n'.join(lines) + '\n}\n'

open('color.css', 'w', encoding='utf-8').write(doc)
print('variables', len(lines), 'suffixed', renamed)
