"""public/icon-512.png 한 장으로 안드로이드 앱 아이콘과 시작 화면 그림을 만든다.
쓰는 법: python3 scripts/android-icons.py   (저장소 맨 위에서, Pillow 필요)
아이콘을 바꾸면 public/icon-512.png를 바꾼 뒤 이 스크립트를 다시 돌린다."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
res = root / 'android/app/src/main/res'
icon = Image.open(root / 'public/icon-512.png').convert('RGBA')
bg = icon.getpixel((4, 4))  # 아이콘 바깥 테두리 색 (적응형 아이콘 배경으로 쓴다)
BG_HEX = '#%02X%02X%02X' % bg[:3]
SPLASH_BG = (0x11, 0x10, 0x13, 255)  # 홈 화면 바탕색

DENS = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
for name, k in DENS.items():
    d = res / f'mipmap-{name}'
    s = round(48 * k)
    icon.resize((s, s), Image.LANCZOS).save(d / 'ic_launcher.png')
    # 둥근 아이콘
    big = icon.resize((s * 4, s * 4), Image.LANCZOS)
    mask = Image.new('L', big.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, big.size[0] - 1, big.size[1] - 1), fill=255)
    big.putalpha(mask)
    big.resize((s, s), Image.LANCZOS).save(d / 'ic_launcher_round.png')
    # 적응형 아이콘 앞그림: 108dp 가운데 72dp에 아이콘 전체를 넣는다 (바깥은 배경색이 채운다)
    f = round(108 * k)
    inner = round(72 * k)
    fg = Image.new('RGBA', (f, f), (0, 0, 0, 0))
    fg.paste(icon.resize((inner, inner), Image.LANCZOS), ((f - inner) // 2, (f - inner) // 2))
    fg.save(d / 'ic_launcher_foreground.png')

(res / 'values/ic_launcher_background.xml').write_text(
    f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">{BG_HEX}</color>\n</resources>\n', encoding='utf-8')

# 시작 화면: 어두운 바탕 가운데에 아이콘
for p in sorted(res.glob('drawable*/splash.png')):
    w, h = Image.open(p).size
    im = Image.new('RGBA', (w, h), SPLASH_BG)
    s = round(min(w, h) * 0.34)
    card = icon.resize((s, s), Image.LANCZOS)
    r = round(s * 0.2)
    mask = Image.new('L', (s * 4, s * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s * 4 - 1, s * 4 - 1), radius=r * 4, fill=255)
    im.paste(card, ((w - s) // 2, (h - s) // 2), mask.resize((s, s), Image.LANCZOS))
    im.convert('RGB').save(p, optimize=True)
print('icon background', BG_HEX)
