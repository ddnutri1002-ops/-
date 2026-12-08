"""소고기만큼 단백질 많은 식품 TOP 5 — 숏츠 제작 패키지 생성기

사용법
 1. data_input.csv 의 '단백질_g_100g' 칸에 식약처 식품영양성분 DB(K-FIND) 수치를 입력합니다.
    (DB_정확한_식품명, 수분, 나트륨, 조회일도 함께 적어 두세요.)
 2. 한끼_가식부_g 는 실제로 저울에 달아 본 값으로 바꿔도 됩니다.
 3. 이 폴더의 상위(저장소 루트)에서 실행:  python3 02_소고기단백질_숏츠/00_대본/generate_package.py
 4. 순위·대본·자막·이미지 프롬프트·장면 폴더가 수치에 맞게 다시 만들어집니다.

수치가 비어 있으면 【확인필요】 표시를 남기고, 순위는 '가안'으로 표시합니다.
이 스크립트는 수치를 추정하거나 채워 넣지 않습니다.
"""
import csv, os, re
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSV = os.path.join(HERE, "data_input.csv")
TODO = "【확인필요】"
READ_SPEED = (5.5, 6.5)          # 글자/초 (공백 제외). 50~80대 대상 느린 TTS ~ 보통 TTS
MAX_SEC = 50
SIMILAR_MIN = 0.90               # 소고기의 90% 이상이면 '소고기만큼'으로 인정
PROVISIONAL = ["chicken_breast", "tuna", "pork_tenderloin", "mackerel", "salmon"]  # 데이터 입력 전 가안 순서(근거 아님)

STYLE = ("photorealistic high-resolution food photography, natural soft window light, "
         "everyday Korean home dining table, warm light wooden tabletop, minimal props, "
         "true-to-life portion size, realistic texture and color, no garnish overload, "
         "no text, no numbers, no letters, no logo, no watermark, vertical composition --ar 9:16")

IMG = {
 "chicken_breast": "one single skinless chicken breast fillet (about 100 g, roughly the size of an adult palm), "
                   "simply pan-grilled and sliced into 5 pieces, on a plain white ceramic plate, a few lettuce leaves on the side",
 "pork_tenderloin": "about 100 g of pork tenderloin, gently pan-seared and cut into 6 thick medallions, "
                    "tender and juicy, on a plain white plate, small dish of ssamjang beside it",
 "pork_loin": "about 100 g of thinly sliced lean pork loin, simply stir-grilled, on a plain white plate",
 "mackerel": "one piece of Korean grilled mackerel (godeungeo-gui), a single fillet portion about 70 g edible weight, "
             "crispy golden skin, on a rectangular white fish plate, a small bowl of rice softly out of focus",
 "tuna": "6 to 7 slices of fresh deep-red tuna sashimi (about 70 g total) neatly arranged on a white plate, "
         "a little wasabi and soy sauce dish, clean and simple",
 "salmon": "one pan-seared salmon fillet piece about 70 g, pink flesh with golden crust, on a white plate, a few greens",
 "pollock": "one piece of Korean braised pollock (dongtae-jjim) about 70 g, soft white flesh in light red sauce, "
            "in a shallow ceramic bowl, steam rising",
 "squid": "half of a squid (about 100 g), lightly blanched and sliced into rings, on a white plate, small dish of chojang",
}
IMG_HOOK = ("sizzling slices of marbled Korean hanwoo beef sirloin (about 100 g) on a black cast-iron grill pan "
            "on a Korean home dining table, wisps of steam, close-up, appetizing, a pair of stainless steel chopsticks")
IMG_INTRO = ("overhead flat-lay of raw protein foods on a large wooden cutting board: a portion of raw beef sirloin in the "
             "center, surrounded by a raw chicken breast, a raw mackerel fillet, a block of red tuna, a raw pork tenderloin "
             "and a salmon fillet, each roughly one-meal sized, clean and fresh")
IMG_TIP = ("a balanced Korean home meal for an older adult: a small bowl of steamed egg (gyeran-jjim) made from 2 eggs, "
           "3 to 4 pieces of soft braised tofu, one piece of grilled fish, a small portion of tender braised meat, "
           "a bowl of rice and a bowl of vegetable soup, soft textures, top-down 45-degree angle")
IMG_KIDNEY = ("a friendly Korean doctor in a white coat talking warmly with an elderly Korean patient in a bright clinic "
              "consultation room, a simple meal tray on the desk, reassuring mood, photorealistic")
IMG_OUTRO = ("bright overhead shot of a Korean home dining table with several small cooked protein dishes - grilled fish, "
             "sliced chicken breast, tofu, steamed egg, lean meat - neatly arranged, generous empty space at top and bottom, "
             "warm cheerful mood")


def num(s):
    s = (s or "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def fmt(x, nd=1):
    if x is None:
        return TODO
    s = f"{x:.{nd}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
by = {r["key"]: r for r in rows}
ref = next(r for r in rows if r["구분"] == "기준")
B = num(ref["단백질_g_100g"])
cands = [r for r in rows if r["구분"] == "후보"]
filled = [r for r in cands if num(r["단백질_g_100g"]) is not None]
data_complete = B is not None and len(filled) >= 5

warnings = []
if data_complete:
    ok = [r for r in filled if num(r["단백질_g_100g"]) >= B * SIMILAR_MIN]
    ok.sort(key=lambda r: num(r["단백질_g_100g"]), reverse=True)
    # 같은 동물의 대안 부위(돼지 안심/등심)는 높은 쪽 하나만
    seen, top = set(), []
    for r in ok:
        grp = r["key"].split("_")[0]
        if grp in seen:
            continue
        seen.add(grp); top.append(r)
    if len(top) < 5:
        warnings.append(f"소고기의 {int(SIMILAR_MIN*100)}% 이상인 후보가 {len(top)}개뿐입니다. 후보를 추가하거나 기준을 확인하세요.")
    top = top[:5]
else:
    top = [by[k] for k in PROVISIONAL]
    warnings.append("공식 수치가 입력되지 않아 순위는 '가안'입니다. 수치 입력 후 다시 실행하세요.")


def meal(r):
    p, w = num(r["단백질_g_100g"]), num(r["한끼_가식부_g"])
    return None if p is None or w is None else p * w / 100


def cmp_phrase(r):
    p = num(r["단백질_g_100g"])
    if p is None or B is None:
        return "소고기 못지않아요"
    q = p / B
    if q >= 1.10: return "소고기보다 많아요"
    if q >= 0.97: return "소고기와 비슷해요"
    return "소고기에 버금가요"


# ---------------- 장면 구성 (카운트다운 5위 → 1위) ----------------
scenes = []
scenes.append(dict(t="0~4", nar="소고기만 드세요? 소고기만큼 단백질 많은 음식, 1위까지 꼭 보세요!",
                   sub="소고기만 드세요?\n1위까지 꼭 보세요!", img=IMG_HOOK))
scenes.append(dict(t="4~9", nar="같은 무게로 비교해, 한 끼 양까지 알려드려요.",
                   sub=f"소고기 등심 100g = 단백질 {fmt(B)}g\n이만큼 든 음식 TOP 5", img=IMG_INTRO))
ranked = list(reversed(top))   # 5위부터
for i, r in enumerate(ranked):
    rank = 5 - i
    m = meal(r)
    m_say = TODO if m is None else f"약 {round(m)}"
    spoken = re.sub(r"\(.*?\)", "", r["한끼_표현"]).strip()
    nar = f"{rank}위 {r['화면_식품명']}! {cmp_phrase(r)}. {spoken}에 단백질 {m_say}그램."
    sub = (f"{rank}위 {r['화면_식품명']}\n"
           f"100g당 단백질 {fmt(num(r['단백질_g_100g']))}g (소고기 {fmt(B)}g)\n"
           f"{r['한끼_표현']}({fmt(num(r['한끼_가식부_g']),0)}g) = 약 {fmt(m,0) if m is not None else TODO}g")
    scenes.append(dict(t="", nar=nar, sub=sub, img=IMG.get(r["key"], r["화면_식품명"]), key=r["key"]))
scenes.append(dict(t="32~40", nar="임상영양사 팁! 생선, 달걀, 두부, 고기를 골고루. 씹기 힘들면 찜이나 조림으로 드세요.",
                   sub="한 가지만 X → 골고루 O\n씹기 힘들면 찜·조림으로", img=IMG_TIP))
scenes.append(dict(t="40~44", nar="콩팥이 안 좋으시면 단백질 양은 꼭 주치의와 상의하세요.",
                   sub="콩팥(신장) 질환이 있다면\n단백질 양은 주치의와 상의", img=IMG_KIDNEY))
scenes.append(dict(t="44~48", nar="단백질은 골고루가 답! 저장하시고, 가족 단톡방에도 보내 주세요.",
                   sub="단백질은 골고루!\n저장 · 가족에게 공유", img=IMG_OUTRO))

# 시간 배분: 글자 수 비례(6.0자/초 가정)
t = 0.0
for s in scenes:
    sample = s["nar"].replace(TODO, "23")
    s["chars"] = len(re.sub(r"\s", "", sample))
    dur = s["chars"] / 6.0
    s["time"] = f"{t:.0f}~{t+dur:.0f}초"
    t += dur
total_chars = sum(s["chars"] for s in scenes)
sec_lo, sec_hi = total_chars / READ_SPEED[1], total_chars / READ_SPEED[0]
if sec_hi > MAX_SEC:
    warnings.append(f"느린 TTS({READ_SPEED[0]}자/초) 기준 {sec_hi:.0f}초 → Vrew 속도를 1.05~1.1배로 올리거나 문장을 줄이세요.")

# ---------------- 파일 출력 ----------------
for d in ["09_BGM_효과음", "10_최종출력"]:
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)
for i, s in enumerate(scenes, 1):
    d = os.path.join(ROOT, f"Scene_{i:02d}"); os.makedirs(d, exist_ok=True)
    open(f"{d}/S{i:02d}_script.txt", "w").write(s["nar"] + "\n")
    open(f"{d}/S{i:02d}_subtitle.txt", "w").write(s["sub"] + "\n")
    open(f"{d}/S{i:02d}_prompt.txt", "w").write(f"{s['img']}, {STYLE}\n")
    open(f"{d}/S{i:02d}_README.txt", "w").write(
        f"예상 시간: {s['time']} (내레이션 {s['chars']}자)\n"
        f"생성한 이미지를 S{i:02d}_img.png 로 저장하세요.\n"
        "음식 양이 프롬프트의 중량과 맞는지 꼭 확인하고, 다르면 재생성하세요.\n")
open(os.path.join(ROOT, "09_BGM_효과음/README.txt"), "w").write(
    "BGM: bgm_main.mp3 (잔잔하고 따뜻한 어쿠스틱, 내레이션보다 -18dB)\n"
    "효과음: sfx_01_whoosh.mp3(순위 전환), sfx_02_ding.mp3(단백질 숫자 강조)\n")
open(os.path.join(ROOT, "10_최종출력/README.txt"), "w").write(
    "최종 영상: 소고기단백질TOP5_숏츠_v1.mp4 / 썸네일: thumbnail.png\n"
    "업로드 전: 00_대본/기획안_전체.md 의 【확인필요】가 하나도 남지 않았는지 확인\n")

open(os.path.join(HERE, "full_script_vrew.txt"), "w").write("\n".join(s["nar"] for s in scenes) + "\n")
open(os.path.join(HERE, "vrew_자막.txt"), "w").write(
    "\n\n".join(f"[장면 {i}]\n{s['sub']}" for i, s in enumerate(scenes, 1)) + "\n")


# ---------------- 기획안 마크다운 ----------------
def cell(x): return x if x else TODO


L = []
A = L.append
A("# 소고기만큼 단백질 많은 식품 TOP 5 — 숏츠 제작안\n")
A(f"_생성일 {date.today()} · 채널: 임상영양사의 식탁 · 9:16 · 40~50초 · 대상 50~80대_\n")
if warnings:
    A("> **⚠ 제작 전 확인**\n" + "\n".join(f"> - {w}" for w in warnings) + "\n")

A("## 1. 공식 데이터 조사 결과와 출처\n")
A("- **1순위 출처:** 식품의약품안전처 식품영양성분 데이터베이스(K-FIND) https://various.foodsafetykorea.go.kr/nutrient/")
A("- **조회 상태:** " + ("모든 TOP 5와 기준 식품 수치 입력 완료" if data_complete else
   "**미확인.** 작성 환경에서 K-FIND 검색 결과가 자바스크립트로만 불러와져 수치를 읽지 못했고, "
   "data.go.kr·foodsafetykorea.go.kr 다른 경로는 네트워크에서 차단되었습니다. "
   "아래 표의 【확인필요】 칸은 K-FIND에서 직접 조회해 `data_input.csv`에 입력해야 합니다."))
A("- **비교 원칙:** 모두 '생것' 가식부 100g 기준으로 비교. 가공(통조림)·건조(황태, 육포) 식품은 순위에서 제외하고 참고로만 표시.\n")
A("| 구분 | 화면 식품명 | K-FIND 검색어 | DB 정확한 식품명 | 상태 | 단백질 g/100g | 수분 g/100g | 나트륨 mg/100g | 조회일 |")
A("|---|---|---|---|---|---:|---:|---:|---|")
for r in rows:
    A(f"| {r['구분']} | {r['화면_식품명']} | {r['DB_검색어']} | {cell(r['DB_정확한_식품명'])} | {r['조리상태']} | "
      f"{cell(r['단백질_g_100g'])} | {cell(r['수분_g_100g'])} | {cell(r['나트륨_mg_100g'])} | {cell(r['조회일'])} |")
A("\n**K-FIND 조회 방법:** 식품으로 찾아보기 → 식품명 검색 → '원재료성 식품' 중 *생것* 항목 선택 → 기준량이 100g인지 확인 → 단백질·수분·나트륨 기록.\n")

A("## 2. 소고기와 TOP 5 단백질 비교표\n")
A(f"기준: **{ref['화면_식품명']}** ({ref['DB_검색어']}) 100g당 단백질 **{fmt(B)} g**, "
  f"{ref['한끼_표현']}({ref['한끼_가식부_g']} g) 기준 약 {fmt(meal(ref),0) if meal(ref) is not None else TODO} g\n")
A("| 순위 | 식품명 | 100g당 단백질 | 실제 한 끼 섭취량(가식부) | 한 끼 단백질 | 소고기 대비(100g당) | 데이터 출처 |")
A("|---|---|---:|---:|---:|---|---|")
for i, r in enumerate(top, 1):
    p = num(r["단백질_g_100g"]); m = meal(r)
    ratio = f"{p/B*100:.0f}%" if p and B else TODO
    A(f"| {i}{'' if data_complete else ' (가안)'} | {r['화면_식품명']} | {fmt(p)} g | {r['한끼_표현']} {r['한끼_가식부_g']} g | "
      f"{fmt(m,1) if m is not None else TODO} g | {ratio} | 식약처 K-FIND {cell(r['DB_정확한_식품명'])} |")
A("\n**함께 소개(순위 외)**\n")
A("| 식품명 | 100g당 단백질 | 한 끼 | 한 끼 단백질 | 비고 |")
A("|---|---:|---:|---:|---|")
for k in ["egg", "tofu", "tuna_can"]:
    r = by[k]; m = meal(r)
    A(f"| {r['화면_식품명']} | {fmt(num(r['단백질_g_100g']))} g | {r['한끼_표현']} {r['한끼_가식부_g']} g | "
      f"{fmt(m,1) if m is not None else TODO} g | {r['메모']} |")
A("\n> 한 끼 중량은 한국인 영양소 섭취기준 식사구성안의 1인 1회 분량(육류 60g, 어패류 70g, 달걀 60g, 두부 80g — 원문 확인 권장)과 "
  "실제 판매 단위(닭가슴살 1팩 100g 등)를 참고한 **기본값**입니다. 촬영용 음식을 저울에 달아 `한끼_가식부_g`를 실측값으로 바꾸는 것을 권장합니다.\n")

A("## 3. TOP 5 선정 이유\n")
A(f"1. **선정 기준:** 생것 100g당 단백질이 소고기({ref['화면_식품명']})의 {int(SIMILAR_MIN*100)}% 이상인 식품 중, "
  "마트·시장에서 쉽게 사고 집에서 조리하기 쉬운 것. 같은 동물의 다른 부위(돼지 안심/등심)는 하나만 포함.")
A("2. **순위 결정:** 공식 수치(100g당 단백질) 높은 순. 스크립트가 자동 정렬하므로 임의 조정 없음.")
A("3. **제외한 것:** 황태·북어·육포처럼 수분이 적은 건조식품은 100g당 수치가 과장되어 보이므로 제외. "
  "참치 통조림은 가공품이라 생것과 순위 비교하지 않고 나트륨 확인용으로만 기록.")
A("4. **달걀·두부:** 100g당 단백질은 소고기보다 적을 수 있어 순위에서 빼고, 부드럽고 값싼 '함께 챙길 식품'으로 팁 장면에 배치.")
A("5. **50~80대 관점:** 고등어·연어·동태처럼 생선을 포함해 씹기 쉽고 지방 구성이 좋은 선택지를 함께 제시. "
  "단백질이 많다고 더 건강하다고 표현하지 않음.\n")

A("## 4. 최종 내레이션 대본\n")
A(f"- 전체 {total_chars}자(공백 제외) → 예상 {sec_lo:.0f}~{sec_hi:.0f}초 (읽기 속도 {READ_SPEED[1]}~{READ_SPEED[0]}자/초)\n")
for i, s in enumerate(scenes, 1):
    A(f"{i}. ({s['time']}) {s['nar']}")
A("")

A("## 5. 장면별 제작표 (Vrew)\n")
A("| 장면 | 시간 | 내레이션 | 화면 자막 | 실사 이미지 프롬프트 |")
A("|---|---|---|---|---|")
for i, s in enumerate(scenes, 1):
    A(f"| {i} | {s['time']} | {s['nar']} | {s['sub'].replace(chr(10), '<br>')} | {s['img']}, {STYLE} |")
A("\n**이미지 공통 주의:** 음식은 실제 중량대로(닭가슴살 1덩이 = 손바닥 크기, 생선 한 토막 = 손바닥 절반). "
  "숫자·글자는 이미지에 넣지 말고 Vrew 자막으로만 표시. 프롬프트의 그램은 생것 가식부 기준이며, 사진은 조리된 모습입니다.\n")

A("## 6. Vrew 복사용\n")
A("### 내레이션 (한 줄 = 한 장면)\n```\n" + "\n".join(s["nar"] for s in scenes) + "\n```\n")
A("### 화면 자막\n```\n" + "\n\n".join(s["sub"] for s in scenes) + "\n```\n")
A("**자막 스타일:** 굵은 고딕 70pt 이상, 흰 글씨+검은 테두리, 단백질 숫자는 노란색 강조, 한 화면 2~3줄 이내.\n")
A("**상단 고정 제목(영상 전체):** `소고기만큼 단백질 많은 음식 TOP 5` — 첫 프레임부터 주제가 보이게 해 이탈을 줄입니다.\n")

# ---------------- 7~9. 업로드 패키지 (제목·썸네일·설명·해시태그) ----------------
names = [r["화면_식품명"] for r in top]
n1, n2, n3 = names[0], names[1], names[2]
food_tags = " ".join("#" + re.sub(r"[^가-힣A-Za-z0-9]", "", n) for n in names)
U = []
W = U.append
W("## 7. 유튜브 제목 (A/B 테스트용 8개)\n")
W("쇼츠 피드에서는 첫 3초 화면이 사실상 썸네일 역할을 하고, 제목은 검색·추천 노출과 공유 미리보기에 쓰입니다. "
  "핵심 키워드 '소고기만큼 단백질'을 앞에 두고, 1위는 제목에서 공개하지 않아 끝까지 보게 만듭니다.\n")
titles = [
 ("추천", "소고기만큼 단백질 많은 음식 TOP 5, 1위는?"),
 ("추천", "고기 씹기 힘드신 부모님께 보여 드리세요 | 단백질 TOP 5"),
 ("추천", f"소고기 vs {n2} vs {n3}, 단백질 승자는?"),
 ("검색형", "소고기만큼 단백질 많은 음식 5가지 | 임상영양사가 한 끼 양으로 정리"),
 ("공감형", "60대부터 단백질, 소고기만 답이 아닙니다"),
 ("호기심형", "냉장고에 있는 이 음식, 소고기만큼 단백질 많습니다"),
 ("권위형", "임상영양사가 알려주는 '소고기급' 단백질 음식 5"),
 ("공유형", "부모님 단백질, 소고기 말고 이것도 됩니다"),
]
for i, (k, t_) in enumerate(titles, 1):
    W(f"{i}. **[{k}]** {t_}")
W("\n- 쓰지 않는 표현: '이것만 먹으면 근육이 산다', '근감소증 예방 음식', '의사도 놀란' 같은 과장·치료 암시 표현.")
W(f"- 3번 제목의 '승자'는 공식 수치 입력 후 실제 1위({n1})와 맞는지 확인하세요.\n")

W("## 8. 썸네일·첫 화면 3가지 안\n")
W("공통 디자인: 글자는 2줄 이내, 한 줄 10자 안팎, 굵은 고딕, 흰 글씨+검은 테두리, 핵심어만 노란색. 휴대폰 화면 기준 위쪽 1/3에 글자를 배치합니다. "
  "이미지 안에는 글자를 생성하지 말고 Vrew·캔바에서 덧입히세요.\n")
thumbs = [
 ("A. 대결형 (추천: 클릭률)", "소고기만큼 단백질!\n1위는 [ ? ]",
  "노란색: '소고기만큼', '1위'",
  "vertical split composition: left half a raw marbled Korean beef sirloin steak on a dark slate plate, right half a "
  "covered silver cloche dome on a white plate hiding the food, dramatic but natural light, clean background, "
  "big empty space at the top third for text"),
 ("B. 장바구니형 (추천: 실용·저장)", "장바구니에 꼭!\n단백질 TOP 5",
  "노란색: 'TOP 5'",
  f"a wicker shopping basket on a Korean market counter filled with fresh raw protein foods - {', '.join(names)} - "
  "neatly packed, bright natural daylight, realistic grocery packaging without any labels, "
  "big empty space at the top third for text"),
 ("C. 전문가 얼굴형 (추천: 신뢰·구독)", "임상영양사가 고른\n'소고기급' 단백질 5",
  "노란색: '소고기급'",
  "본인 사진 사용 권장: 가운 차림으로 음식 한 접시를 들고 정면을 보며 미소. AI 인물 이미지는 실제 임상영양사로 오인될 수 있어 쓰지 않는 것이 좋습니다. "
  "배경용 프롬프트: a bright clean hospital nutrition counseling room, softly blurred, plate of grilled fish and "
  "vegetables on the desk, warm natural light"),
]
for name, text, hl, prompt in thumbs:
    W(f"### {name}\n- 문구: **{text.replace(chr(10), ' / ')}**\n- 강조: {hl}\n- 이미지: {prompt}"
      + ("" if prompt.startswith("본인") else f", {STYLE}") + "\n")

W("## 9. 영상 설명란·해시태그·고정 댓글\n")
W("### 설명란 (복사용)\n```")
W("소고기만 단백질이 많은 게 아닙니다. 같은 무게로 비교하면 소고기만큼 단백질이 많은 음식이 있어요.")
W("대학병원 임상영양사가 식약처 공식 자료로 확인하고, 실제 한 끼 양으로 정리했습니다.")
W("")
W("📌 TOP 5: " + " → ".join(f"{5-i}위 {n}" for i, n in enumerate(reversed(names))))
W("")
W("✔ 단백질은 한 가지 음식보다 생선·달걀·두부·고기를 골고루 드시는 것이 중요합니다.")
W("✔ 씹기 어려우시면 찜·조림 등 부드러운 조리법을 활용하세요.")
W("✔ 콩팥(신장) 질환 등으로 단백질 조절이 필요한 분은 주치의·영양사와 섭취량을 상의하세요.")
W("✔ 이 영상은 일반 건강 정보이며, 개인의 진료를 대신하지 않습니다.")
W("")
W("📩 도움이 되셨다면 저장하시고, 가족·친구 단톡방에도 보내 주세요.")
W("")
dates = sorted({r["조회일"] for r in rows if r["조회일"]})
W(f"[자료 출처] 식품의약품안전처 식품영양성분 데이터베이스(K-FIND), 조회일 {dates[-1] if dates else TODO}")
W("· 생것 가식부 100g 기준 · 한 끼 단백질은 표시 중량으로 계산한 값")
W("")
W("#단백질음식 #시니어건강 #임상영양사")
W("")
W(f"#단백질 #고단백음식 #소고기 {food_tags} #근육건강 #노년건강 #부모님건강 #건강밥상 #임상영양사의식탁 #건강정보 #shorts")
W("```")
W("- 맨 앞 3개(#단백질음식 #시니어건강 #임상영양사)가 제목 위에 표시됩니다. 해시태그는 15개 이내로 유지했습니다.\n")
W("### 태그 입력란 (YouTube Studio)\n```")
W(", ".join(["소고기만큼 단백질", "단백질 많은 음식", "고단백 음식", "단백질 음식 순위", "노인 단백질", "근감소",
            "시니어 건강", "부모님 건강", "임상영양사", "임상영양사의 식탁"] + names))
W("```\n")
W("### 고정 댓글\n```")
W("📌 여러분은 단백질을 어떤 음식으로 가장 자주 챙기세요? 댓글로 알려 주시면 다음 영상 주제로 참고하겠습니다.")
W("※ 콩팥(신장) 질환이 있으시면 단백질 양은 꼭 주치의와 상의하세요.")
W("```\n")
W("### 업로드 체크리스트\n"
  "- [ ] 【확인필요】가 하나도 남지 않았는지 (특히 제목·설명란의 TOP 5 이름)\n"
  "- [ ] 첫 프레임에 상단 고정 제목과 소고기 이미지가 보이는지\n"
  "- [ ] 마지막 장면이 끊기지 않고 첫 장면으로 자연스럽게 이어지는지 (반복 재생 유도)\n"
  "- [ ] 업로드 시간: YouTube Studio → 분석 → '시청자가 YouTube를 이용하는 시간'에서 가장 많은 시간대 1~2시간 전\n"
  "- [ ] 업로드 후 24~48시간 시청 지속률이 낮으면 첫 3초(장면 1)만 바꿔 다음 영상에 반영\n")
L.extend(U)
open(os.path.join(HERE, "업로드_패키지.md"), "w").write("# 업로드 패키지 — 소고기만큼 단백질 많은 식품 TOP 5\n\n"
    + ("> ⚠ 공식 수치 입력 전이라 식품 이름과 순위는 가안입니다.\n\n" if not data_complete else "") + "\n".join(U) + "\n")
open(os.path.join(HERE, "기획안_전체.md"), "w").write("\n".join(L) + "\n")

print(f"장면 {len(scenes)}개, 내레이션 {total_chars}자, 예상 {sec_lo:.0f}~{sec_hi:.0f}초")
print("데이터 완료" if data_complete else "데이터 미입력 → 가안")
for w in warnings:
    print("WARN:", w)
