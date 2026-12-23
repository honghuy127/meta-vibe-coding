"""The coordinator's own reading of the shorthand, written before the first agent call, and the hidden patterns."""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent
RGB = {'R': 'red', 'W': 'white', 'B': 'blue', 'G': 'green', 'Y': 'yellow', 'K': 'black', 'N': 'brown'}
def threads(line):
    line = line.strip(); star = line.endswith('*'); tokens = re.findall(r'[A-Z]\d+|\(|\)\d+', line.rstrip('* ')); stack = [[]]
    for t in tokens:
        if t == '(': stack.append([])
        elif t[0] == ')': g = stack.pop(); stack[-1] += g * int(t[1:])
        else: stack[-1] += [t[0]] * int(t[1:])
    assert len(stack) == 1
    return stack[0] + (stack[0][-2::-1] if star else [])
def picture(text):
    d = dict(l.split(':', 1) for l in text.splitlines() if ':' in l); a, b = threads(d['long']), threads(d['cross'])
    return [''.join(a[x] if (x + y) % 2 == 0 else b[y] for x in range(len(a))) for y in range(len(b))]
GIVEN = {'kitchen-towel.txt': 'name: Kitchen towel\nlong: W8 (R2 W2)3 B4\ncross: W6 (R2 W2)4 B2\n',
 'winter-scarf.txt': 'name: Winter scarf\nlong: ((K2 G1)2 Y1)3 K4\ncross: K4 ((G1 K1)3 Y2)2 K4\n',
 'table-runner.txt': 'name: Table runner\nlong: N4 (W1 N1)5 R3 *\ncross: N3 (W2 (R1 W1)2)2 B1 *\n'}
HIDDEN = {'h1.txt': 'name: One\nlong: R2 W1 B1 *\ncross: G1 Y1 *\n', 'h2.txt': 'name: Two\nlong: (((R1 W1)2 B1)2 G2)3 K1\ncross: ((N3)2 (Y1 (K1 W2)2)3)2\n',
 'h3.txt': 'name: Three\nlong: ((R1 B2)4 W10)5 G1 *\ncross: W12 ((Y3 N1)10 K2)6 R7 *\n', 'h4.txt': 'name: Four\nlong: W10\ncross: R1 (W1 R1)4 *\n'}
BROKEN = {'b1.txt': 'name: Unknown letter\nlong: R2 P3 W1\ncross: W4\n', 'b2.txt': 'name: Bracket not closed\nlong: (R2 W1 B2\ncross: W4\n', 'b3.txt': 'name: No cross threads\nlong: R2 W2\n', 'b4.txt': 'name: Number missing after bracket\nlong: (R2 W1)\ncross: W4\n'}
if __name__ == '__main__':
    assert ''.join(threads('R2 W1 B1 *')) == 'RRWBWRR' and ''.join(threads('(R2 W1)3')) == 'RRW' * 3
    for d, files in (('patterns', GIVEN), ('more', {**HIDDEN, **BROKEN})):
        for n, t in files.items(): (H / d / n).write_text(t)
    out = {n: picture(t) for n, t in {**GIVEN, **HIDDEN}.items()}; (H / 'expected.json').write_text(json.dumps(out))
    print({n: (len(p[0]), len(p)) for n, p in out.items()}, out['h1.txt'])
