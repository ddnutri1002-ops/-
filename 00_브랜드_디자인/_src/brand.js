// 「임상영양사의 식탁」 브랜드 시스템 — 단일 소스(Single source of truth)
// 심볼: "잎사귀 숟가락이 놓인 접시" (Plate + Leaf-Spoon + Nutrient Seed)

const C = {
  forest: '#2E4A3B',   // Deep Forest Green — 메인(신뢰·전문성)
  sage:   '#93AE8F',   // Sage Green — 메인(건강·자연)
  cream:  '#F7F2E8',   // Cream — 메인 배경(따뜻함)
  beige:  '#E9DCC6',   // Warm Beige — 보조
  brown:  '#7A604B',   // Soft Brown — 보조(본문 보조 텍스트)
  yellow: '#E2B65A',   // Muted Yellow — 포인트(5% 이하)
  ink:    '#1F2A24',   // 본문 텍스트(거의 검정에 가까운 녹색)
};

// 심볼 기하(1000x1000 기준)
// 잎사귀 숟가락: 잎(숟가락 머리) + 손잡이(줄기), 잎맥은 마스크로 비움
const LEAF = 'M0,-356 C20,-326 150,-262 146,-146 C142,-62 82,-16 0,-16 C-82,-16 -142,-62 -146,-146 C-150,-262 -20,-326 0,-356 Z';
const VEIN = 'M-8,-268 A8,8 0 0 1 8,-268 L8,-50 A8,8 0 0 1 -8,-50 Z';
const HANDLE = 'M-13,-30 L13,-30 L27,222 A27,27 0 0 1 -27,222 Z';

function symbol({ ring, spoon, seed, vein = 'mask', id = 's', ringWidth = 34, scaleSpoon = 1.06, showRing = true, showSeed = true, spoonT = 'translate(500,500) rotate(45) translate(0,56)' } = {}) {
  return `
  ${showRing ? `<circle class="ring" cx="500" cy="500" r="372" fill="none" stroke="${ring}" stroke-width="${ringWidth}"/>` : ''}
  <g class="spoon" transform="${spoonT} scale(${scaleSpoon})">
    <path d="${LEAF} ${VEIN}" fill="${spoon}" fill-rule="evenodd"/>
    <path d="${HANDLE}" fill="${spoon}"/>
  </g>
  ${showSeed ? `<circle class="seed" cx="318" cy="318" r="40" fill="${seed}"/>` : ''}`;
}

module.exports = { C, LEAF, VEIN, HANDLE, symbol };
