import re
from pathlib import Path


def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in [1,3,5]]
    rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]


def contrast(a,b):
    x,y=sorted([luminance(a),luminance(b)])
    return (y+.05)/(x+.05)


def test_text_palette_wcag_45():
    css=Path('src/aetherstats/web/styles.css').read_text(encoding='utf-8')
    for selector in [':root','body.dark']:
        block=css.split(selector+'{',1)[1].split('}',1)[0]
        values=dict(re.findall(r'(--[\w-]+):(#[0-9a-f]{6}|#fff)\b',block))
        if values.get('--surface')=='#fff':values['--surface']='#ffffff'
        for color in ['--ink','--muted','--accent']:
            assert contrast(values[color],values['--surface'])>=4.5,(selector,color)
    assert contrast('#ffffff','#116b70')>=4.5
