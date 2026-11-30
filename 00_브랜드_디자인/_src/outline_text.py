"""한글 텍스트를 Pretendard 외곽선(path)으로 변환 → text_paths.json
폰트 미설치 환경에서도 로고 글자가 깨지지 않도록 모든 로고 텍스트는 아웃라인으로 사용한다."""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {w: TTFont(os.path.join(HERE, 'fonts', f'Pretendard-{w}.otf')) for w in ['SemiBold', 'Bold', 'ExtraBold', 'Medium']}

def outline(text, weight, size=100, tracking=0.0):
    """size: em 크기(px), tracking: em 단위 자간"""
    f = FONTS[weight]
    upm = f['head'].unitsPerEm
    cmap = f.getBestCmap(); gs = f.getGlyphSet(); hmtx = f['hmtx']
    s = size / upm
    x = 0.0; parts = []
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        # y축 반전: baseline=0, 위쪽이 음수
        tp = TransformPen(pen, (s, 0, 0, -s, x, 0))
        gs[g].draw(tp)
        d = pen.getCommands()
        if d: parts.append(d)
        x += hmtx[g][0] * s + tracking * size
    width = x - tracking * size
    return {'d': ' '.join(parts), 'width': round(width, 2)}

OUT = {
    'full_bold':   outline('임상영양사의 식탁', 'Bold', 100, -0.02),
    'pre_semi':    outline('임상영양사의', 'SemiBold', 100, -0.02),
    'space_semi':  outline(' ', 'SemiBold', 100, 0),
    'sik_xbold':   outline('식탁', 'ExtraBold', 100, -0.02),
    'en_caption':  outline("CLINICAL DIETITIAN'S TABLE", 'Medium', 100, 0.18),
}
# 참고 메트릭(한글 캡하이트 근사): Pretendard 한글은 대략 0.72em 높이
json.dump(OUT, open(os.path.join(HERE, 'text_paths.json'), 'w'), ensure_ascii=False)
for k, v in OUT.items(): print(k, v['width'])
