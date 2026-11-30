from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

L, R = 64, 960
W = R - L
DECK = '#5a554d'
INK, GRAY, RED, BLUE = '#141414', '#535452', '#b3222a', '#2e4a6b'
img = Image.new('RGB', (1024, 1024), '#f4f1ea')
d = ImageDraw.Draw(img)
directory = Path('/usr/share/fonts/truetype/dejavu')
sans, bold, serif = 'DejaVuSans', 'DejaVuSans-Bold', 'DejaVuSerif-Bold'
italic = 'DejaVuSans-Oblique' if (directory / 'DejaVuSans-Oblique.ttf').exists() else sans

@lru_cache(None)
def font(face, size):
    return ImageFont.truetype(str(directory / (face + '.ttf')), size)

def box(s, f):
    return d.textbbox((0, 0), s, font=f)

def height(s, f):
    a, b, c, e = box(s, f)
    return e - b

def check(ok, message):
    if not ok:
        print(f'Overflow: {message}')
        raise ValueError(message)

def text(s, f, x, y, color=INK, center=False):
    a, b, c, e = box(s, f)
    if center:
        x = round(x - (c-a)/2)
    bottom = y + e-b
    check(L <= x and x+c-a <= R and 0 <= y <= bottom <= 1024, s)
    d.text((x-a, y-b), s, font=f, fill=color)
    return bottom

def wrap(s, f, width=W):
    lines = ['']
    for word in s.split():
        trial = (lines[-1] + ' ' + word).strip()
        if lines[-1] and d.textlength(trial, font=f) > width:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines

def fit(s, face, size, maxlines, room, width=W):
    for n in range(size, 9, -1):
        f = font(face, n)
        lines = wrap(s, f, width)
        if (len(lines) <= maxlines and sum(height(t, f) for t in lines) + 5*(len(lines)-1) <= room
                and all(box(t,f)[2]-box(t,f)[0] <= width for t in lines)):
            return f, lines
    check(False, f'no fitting size for {s}')

def rule(y, thickness=1, color=INK):
    d.rectangle((L,y,R-1,y+thickness-1), fill=color)

def tag(s, y, lead=False):
    f = font(bold, 18 if lead else 17)
    a,b,c,e = box(s, f)
    h = 28 if lead else 26
    check(c-a+22 <= W and 0 <= y <= y+h <= 1024 and e-b <= h-4, s)
    d.rectangle((L,y,L+c-a+21,y+h-1), outline=RED if lead else BLUE, fill=RED if lead else None, width=2)
    text(s, f, L+11, y+(h-e+b)//2, 'white' if lead else BLUE)
    return y+h

stories = [
    ('YEMEN/SAUDI ARABIA', 'Saudi-led coalition intercepts Houthi missiles aimed at Riyadh', 'Coalition threatens response; Pakistan deploys troops to Saudi Arabia'),
    ('UKRAINE', 'Russian strikes hit energy grid as winter nears; three killed', 'Moscow says it downed 1,017 drones in a single night; US-mediated talks continue'),
    ('GAZA', 'Israeli strike on marked MSF clinic kills two aid workers', 'UN outraged; Israel approves pilot international stabilization force'),
    ('TAIWAN', 'DPP doubles its city strongholds in local elections', 'Taipei flips to KMT; Beijing: reunification “cannot be stopped”'),
    ('DR CONGO', 'Ebola deaths pass 6,000 — worst outbreak on record', '6,025 deaths, 12,254 infections across the region'),
    ('ALASKA / THE HAGUE', 'M7.4 quake triggers tsunami advisory; Duterte ICC trial opens', 'Advisory downgraded within hours; trial begins Monday in The Hague'),
]

rule(19,2)
rule(24)
y = text('THE WORLD', font(serif,72), 512, 35, center=True) + 12
sub = 'SUNDAY · 29 NOVEMBER 2026 · WORLD NEWS IN SEVEN STORIES'
f = font(sans,22)
steps = [d.textlength(ch,font=f)+1.4 for ch in sub]
x = (1024-sum(steps)+1.4)/2
for ch, step in zip(sub, steps):
    a,b,_,_ = box(ch,f)
    text(ch,f,round(x)+a,y+b,BLUE)
    x += step
y += box(sub,f)[3]+11
rule(y)
y = tag('SPAIN',y+20,True)+9
f, lines = fit("FAR RIGHT AND PP WIN SPANISH SNAP ELECTION — SÁNCHEZ'S EIGHT-YEAR RULE ENDS",bold,44,3,133)
for line in lines:
    y = text(line,f,L,y)+5
deck = 'First right-wing government since the Franco era; Vox enters coalition'
f,_ = fit(deck,sans,24,1,28)
y = text(deck,f,L,y+7,DECK)+8
rule(y,3)
y += 3

# Divide remaining space exactly, reserving the footer before fitting rows.
for i,(label,title,deck) in enumerate(stories):
    end = y + (947-y)//(len(stories)-i)
    cursor = tag(label,y+18)+5
    df,_ = fit(deck,sans,20,1,21)
    room = end-cursor-9-height(deck,df)-4
    hf,_ = fit(title,bold,30,1,room,W-20 if label == 'DR CONGO' else W)
    cursor = text(title,hf,L,cursor)+9
    bottom = text(deck,df,L,cursor,DECK)
    check(bottom <= end-4, f'{label} deck ends at {bottom}, divider at {end}')
    y = end
    rule(y,color='#96948e')

y = text('Rescued: 1,000 migrants off Crete · Swiss voters ease arms-export rules',font(italic,20),512,y+12,GRAY,True)
y = text('PAGE ONE · WORLD EDITION',font(bold,12),512,y+11,BLUE,True)
check(y <= 1000, f'footer ends at {y}')
img.save('entry.png', optimize=True)
print(f"RENDER OK — {Path('entry.png').stat().st_size:,} bytes")
