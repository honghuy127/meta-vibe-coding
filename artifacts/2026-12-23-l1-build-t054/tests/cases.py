"""Hidden cases, written before the first agent call. python cases.py writes the scale files and the expected rows and totals."""
import json, random, sys
from pathlib import Path
H = Path(__file__).resolve().parent
PRODUCTS = ['TOMATOES TINNED', 'PASTA 500G', 'RICE', 'BREAD', 'APPLES', 'POTATOES', 'BEANS TINNED', 'MILK UHT', 'CARROTS', 'FLOUR 1KG']
def scale(seed, days, count, names, broken):
    rnd, blocks, rows, held, named = random.Random(seed), [], [], [], []; number = rnd.randint(100, 5000)
    last = None
    for i in range(count):
        number += 1
        product, grams, day = rnd.choice(PRODUCTS), rnd.randint(200, 24000), days[i * len(days) // count]
        if last and i % 17 == 0: product, grams = last  # Two real weighings that are the same.
        last = product, grams
        lines = [f'D {day}', f'P {product}', f'W {grams / 1000:07.3f}'.replace('.', ',')]
        kind = 'named' if rnd.random() < .22 else 'in'
        if kind == 'named': lines.append(f'K {rnd.choice(names)}')
        if rnd.random() < .5 or len(lines) == 3: lines.append(f'T {rnd.randint(50, 400) / 1000:07.3f}'.replace('.', ','))
        if rnd.random() < .5: lines.append(f'U {rnd.randint(1, 4)}')
        if kind == 'in' and rnd.random() < .12: lines.append(f'N for {rnd.choice(names)}, call first')
        if i in broken: lines = [l for l in lines if not l.startswith(broken[i])]
        rnd.shuffle(lines)
        blocks.append([f'@{number:05d}', *lines])
        iso = f'20{day[4:]}-{day[2:4]}-{day[:2]}'
        if kind == 'named': named.append(number)
        elif i in broken: held.append(number)
        else: rows.append([iso, product, grams])
    return '\r\n'.join(l for b in blocks for l in b) + '\r\n', rows, held, named
def totals(events):
    points, doubled = {}, set()
    for house, what in events:
        if what == 'rake':
            if points.get(house + 1): points[house + 1].pop()
        elif what == 'hand': doubled.add(house)
        else:
            points.setdefault(house, []).append(what * (2 if house in doubled else 1)); doubled.discard(house)
    return {h: sum(points.get(h, [])) for h in range(1, 31)}
CONTEST = {'plain': [(1, 3), (2, 5), (1, 2), (30, 4)],
 'rake takes only the latest, once each': [(5, 4), (5, 2), (4, 'rake'), (4, 'rake'), (4, 'rake'), (5, 3)],
 'rake on nothing is not kept, and 30 has no neighbour': [(7, 'rake'), (8, 5), (30, 'rake'), (1, 2)],
 'two hands double once; doubled points raked are gone': [(9, 'hand'), (9, 'hand'), (9, 5), (9, 1), (8, 'rake'), (8, 'rake'), (9, 2)],
 'hand survives a rake': [(12, 3), (12, 'hand'), (11, 'rake'), (12, 4)]}
def big(seed=54):
    rnd = random.Random(seed)
    return [(rnd.randint(1, 30), rnd.choices(['rake', 'hand', rnd.randint(1, 5)], [1, 1, 5])[0]) for _ in range(180)]
def main():
    text, *_ = scale(1, ['301126', '021226', '041226'], 40, ['Maria Sample', 'Tom Example', 'Ines Placeholder'], {11: 'W'})
    (H / 'sample.txt').write_bytes(text.encode())
    (H / 'stock-list.csv').write_bytes('date,product,weight_kg\r\n2026-11-23,RICE,12.500\r\n2026-11-24,BREAD,4.200\r\n2026-11-25,"BEANS, DRIED",3.000\r\n'.encode())
    text, rows, held, named = scale(2, ['071226', '091226', '111226', '121226'], 310, ['Olga Fictional', 'Bread Baker', 'Yusuf Invented', 'Anna-Lena Madeup', "Pat O'Nobody"], {20: 'W', 90: 'P', 91: 'D', 200: 'W', 309: 'W'})
    (H / 'hidden.txt').write_bytes(text.encode())
    events = big(); removed = 57
    contest = {n: {'events': e, 'totals': totals(e)} for n, e in {**CONTEST, 'whole evening': events, 'whole evening without entry 58': events[:removed] + events[removed + 1:]}.items()}
    (H / 'expected.json').write_text(json.dumps({'rows': rows, 'held': held, 'named': named, 'contest': contest}, indent=1))
    print(len(rows), held, len(named), contest['two hands double once; doubled points raked are gone']['totals'][9], contest['whole evening']['totals'])
main()
