// 전체 브랜드 에셋 빌드: node build.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { C, symbol } = require('./brand');
const T = JSON.parse(fs.readFileSync(path.join(__dirname, 'text_paths.json'), 'utf8'));
const OUT = path.join(__dirname, '..');
const FURL = 'file://' + encodeURI(path.join(__dirname, 'fonts'));
const fontData = (w) => 'data:font/otf;base64,' + fs.readFileSync(path.join(__dirname, 'fonts', `Pretendard-${w}.otf`)).toString('base64');
const dir = (d) => { const p = path.join(OUT, d); fs.mkdirSync(p, { recursive: true }); return p; };

// ---------- 로고 구성 요소 ----------
// 워드마크: "임상영양사의" SemiBold + "식탁" ExtraBold (아웃라인, em=100 기준 baseline 0)
function wordmark(color, color2 = color) {
  const x2 = T.pre_semi.width + T.space_semi.width + 4;
  return {
    svg: `<path d="${T.pre_semi.d}" fill="${color}"/><path transform="translate(${x2},0)" d="${T.sik_xbold.d}" fill="${color2}"/>`,
    width: x2 + T.sik_xbold.width,
  };
}

// 가로형 락업(워터마크): 심볼(1000 단위) + 워드마크
// 심볼 높이 1000 기준, 텍스트 em = 400 → 한글 글자 높이 ≈ 300
function lockupH({ ring, spoon, seed, text, text2, symbolOpts = {} }) {
  const em = 400, gap = 150;
  const wm = wordmark(text, text2 || text);
  const k = em / 100;
  const tx = 1000 + gap;
  // 한글 시각 중심 보정: Pretendard 한글은 baseline 위 ~0.74em ~ 아래 ~0.06em → 중심 ≈ -0.34em
  const ty = 500 + 0.34 * em;
  return `<g id="root">
    <g>${symbol({ ring, spoon, seed, id: 'lk', ...symbolOpts })}</g>
    <g transform="translate(${tx},${ty}) scale(${k})">${wm.svg}</g>
  </g>`;
}

const page = (body, { w, h, bg = 'transparent' }) => `<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;padding:0;background:${bg};width:${w}px;height:${h}px;overflow:hidden}svg{display:block}</style></head><body>${body}</body></html>`;

async function shot(browser, html, { w, h, out, transparent = false, scale = 1 }) {
  const p = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, omitBackground: transparent });
  await p.close();
}

// root 그룹의 bbox를 측정해 여백을 둔 tight viewBox SVG 생성
async function tightSVG(browser, inner, pad = 40) {
  const p = await browser.newPage();
  await p.setContent(`<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">${inner}</svg>`);
  const b = await p.evaluate(() => { const r = document.getElementById('root').getBBox(); return { x: r.x, y: r.y, w: r.width, h: r.height }; });
  await p.close();
  const vb = [b.x - pad, b.y - pad, b.w + pad * 2, b.h + pad * 2].map((v) => +v.toFixed(2));
  return { vb, svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb.join(' ')}">${inner}</svg>` };
}

(async () => {
  const browser = await chromium.launch();
  const D1 = dir('01_프로필로고'), D2 = dir('02_워터마크'), D3 = dir('03_쇼츠인트로'), D4 = dir('04_컬러가이드');

  // ===== DESIGN 1. 프로필 로고 (심볼 단독, 1:1) =====
  const profileSVG = (bg, ring, spoon, seed) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><rect width="1000" height="1000" fill="${bg}"/>
    <g transform="translate(500,500) scale(0.93) translate(-500,-500)">${symbol({ ring, spoon, seed, id: 'p', ringWidth: 44, scaleSpoon: 1.1 })}</g></svg>`;
  const prof = profileSVG(C.forest, C.sage, C.cream, C.yellow);
  const profAlt = profileSVG(C.cream, C.sage, C.forest, C.yellow);
  fs.writeFileSync(path.join(D1, 'profile_logo_forest.svg'), prof);
  fs.writeFileSync(path.join(D1, 'profile_logo_cream.svg'), profAlt);
  for (const [svg, name] of [[prof, 'profile_logo_forest'], [profAlt, 'profile_logo_cream']]) {
    for (const s of [800, 2048]) {
      await shot(browser, page(svg.replace('<svg ', `<svg width="${s}" height="${s}" `), { w: s, h: s }), { w: s, h: s, out: path.join(D1, `${name}_${s}.png`) });
    }
  }
  // 심볼 단독 투명 원본
  const symT = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">${symbol({ ring: C.sage, spoon: C.forest, seed: C.yellow, id: 'st' })}</svg>`;
  fs.writeFileSync(path.join(D1, 'symbol_only_transparent.svg'), symT);
  await shot(browser, page(symT.replace('<svg ', '<svg width="1000" height="1000" '), { w: 1000, h: 1000 }), { w: 1000, h: 1000, out: path.join(D1, 'symbol_only_transparent_1000.png'), transparent: true });

  // 원형 크롭 & 소형 사이즈 검수 시트
  {
    const sizes = [176, 98, 48, 36, 24];
    const cell = (bg, svg, s) => `<div style="display:flex;flex-direction:column;align-items:center;gap:10px"><div style="width:${s}px;height:${s}px;border-radius:50%;overflow:hidden">${svg.replace('<svg ', `<svg width="${s}" height="${s}" `)}</div><span style="font:500 13px Pretendard;color:${bg === 'dark' ? '#aaa' : '#666'}">${s}px</span></div>`;
    const row = (bg, svg) => `<div style="display:flex;gap:34px;align-items:flex-end;padding:30px 40px;background:${bg === 'dark' ? '#0f0f0f' : '#ffffff'}">${sizes.map((s) => cell(bg, svg, s)).join('')}</div>`;
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:Pretendard;src:url(${fontData('Medium')})}body{margin:0}</style></head><body>${row('light', prof)}${row('dark', prof)}</body></html>`;
    await shot(browser, html, { w: 760, h: 520, out: path.join(D1, 'check_small_sizes.png'), scale: 2 });
  }

  // ===== DESIGN 2. 워터마크 (가로형, 투명 PNG) =====
  const variants = {
    'watermark_color':        { ring: C.sage,   spoon: C.forest, seed: C.yellow, text: C.forest },
    'watermark_white':        { ring: '#FFFFFF', spoon: '#FFFFFF', seed: C.yellow, text: '#FFFFFF' },
    'watermark_forest':       { ring: C.forest, spoon: C.forest, seed: C.yellow, text: C.forest },
    'watermark_white_mono':   { ring: '#FFFFFF', spoon: '#FFFFFF', seed: '#FFFFFF', text: '#FFFFFF' },
    'watermark_forest_mono':  { ring: C.forest, spoon: C.forest, seed: C.forest, text: C.forest },
    'watermark_cream_ondark': { ring: C.sage,   spoon: C.cream,  seed: C.yellow, text: C.cream },
  };
  let wmVB;
  for (const [name, v] of Object.entries(variants)) {
    const { vb, svg } = await tightSVG(browser, lockupH(v), 30);
    wmVB = vb;
    fs.writeFileSync(path.join(D2, `${name}.svg`), svg);
    const W = 1600, H = Math.round((W * vb[3]) / vb[2]);
    await shot(browser, page(svg.replace('<svg ', `<svg width="${W}" height="${H}" `), { w: W, h: H }), { w: W, h: H, out: path.join(D2, `${name}.png`), transparent: true });
    // 흰색 + 그림자(복잡한 실사 배경용)
    if (name === 'watermark_white') {
      const pad = 40;
      const html = page(`<div style="padding:${pad}px">${svg.replace('<svg ', `<svg width="${W}" height="${H}" style="filter:drop-shadow(0 4px 14px rgba(0,0,0,.35))" `)}</div>`, { w: W + pad * 2, h: H + pad * 2 });
      await shot(browser, html, { w: W + pad * 2, h: H + pad * 2, out: path.join(D2, 'watermark_white_shadow.png'), transparent: true });
    }
  }
  // 워터마크 미리보기 시트 (밝은/어두운/실사 톤 배경)
  {
    const v = (n) => fs.readFileSync(path.join(D2, `${n}.svg`), 'utf8').replace('<svg ', '<svg width="300" ');
    const tile = (bg, n, label, light) => `<div style="position:relative;width:360px;height:220px;border-radius:14px;overflow:hidden;background:${bg};display:flex;align-items:center;justify-content:center">${v(n)}<span style="position:absolute;left:14px;bottom:10px;font:500 12px Pretendard;color:${light ? 'rgba(0,0,0,.55)' : 'rgba(255,255,255,.7)'}">${label}</span></div>`;
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:Pretendard;src:url(${fontData('Medium')})}body{margin:0;background:#fff;padding:28px;display:grid;grid-template-columns:repeat(3,360px);gap:20px}</style></head><body>
      ${tile('#FFFFFF', 'watermark_color', '컬러 · 흰 배경', 1)}
      ${tile(C.cream, 'watermark_forest', '짙은 녹색 · 크림 배경', 1)}
      ${tile('linear-gradient(135deg,#f3e6cf,#d9c7a6)', 'watermark_color', '컬러 · 밝은 실사 톤', 1)}
      ${tile('#111', 'watermark_white', '흰색 · 어두운 배경', 0)}
      ${tile(C.forest, 'watermark_cream_ondark', '크림 · 브랜드 녹색 배경', 0)}
      ${tile('linear-gradient(135deg,#3b4a33,#7c6a4a 55%,#2b2b2b)', 'watermark_white', '흰색 · 어두운 실사 톤', 0)}
    </body></html>`;
    await shot(browser, html, { w: 1176, h: 536, out: path.join(D2, 'preview_backgrounds.png'), scale: 2 });
  }

  // ===== DESIGN 3. 쇼츠 인트로 (1080x1920) =====
  // 인트로: full = 세로형 락업(크림 배경), overlay = 가로형 락업(투명) → 워터마크 자리로 이동
  const introHTML = (mode, pal = { ring: C.sage, spoon: C.forest, seed: C.yellow, text: C.forest, shadow: false }) => {
    const vb = wmVB; // 워터마크 tight viewBox [x,y,w,h]
    const em = mode === 'full' ? 150 : 400;
    const wmw = (T.pre_semi.width + T.space_semi.width + 4 + T.sik_xbold.width) * em / 100;
    const tx = mode === 'full' ? 500 - wmw / 2 : 1150;
    const ty = mode === 'full' ? 1215 : 500 + 0.34 * 400;
    const k = em / 100, x2 = (T.pre_semi.width + T.space_semi.width + 4) * k;
    const enS = 0.36, enW = T.en_caption.width * enS;
    return `<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:transparent}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <rect id="bg" width="1080" height="1920" fill="${mode === 'full' ? C.cream : 'none'}"/>
  <g id="lock" ${pal.shadow ? 'style="filter:drop-shadow(0 3px 10px rgba(0,0,0,.35))"' : ''}>
    <circle id="ring" cx="500" cy="500" r="372" fill="none" stroke="${pal.ring}" stroke-width="34" transform="rotate(-90 500 500)"/>
    <g id="spoonWrap">${symbol({ spoon: pal.spoon, showRing: false, showSeed: false, id: 'i' })}</g>
    <circle id="seed" cx="318" cy="318" r="40" fill="${pal.seed}"/>
    <g id="txt">
      <path id="t1" transform="translate(${tx},${ty}) scale(${k})" d="${T.pre_semi.d}" fill="${pal.text}"/>
      <path id="t2" transform="translate(${tx + x2},${ty}) scale(${k})" d="${T.sik_xbold.d}" fill="${pal.text}"/>
      ${mode === 'full' ? `<path id="t3" transform="translate(${500 - enW / 2},${ty + 110}) scale(${enS})" d="${T.en_caption.d}" fill="${C.brown}"/>` : ''}
    </g>
  </g>
</svg>
<script>
const MODE='${mode}', VB=${JSON.stringify(vb)};
const C2 = 2*Math.PI*372;
const $=(id)=>document.getElementById(id);
const ring=$('ring'); ring.setAttribute('stroke-dasharray', C2);
const clamp=(x)=>Math.max(0,Math.min(1,x));
const seg=(t,a,b)=>clamp((t-a)/(b-a));
const easeOut=(x)=>1-Math.pow(1-x,3);
const easeInOut=(x)=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const backOut=(x)=>{const c1=1.4,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);};
// 배치: full = 세로 락업 0.62배 중앙 / overlay = 가로 락업 폭 860px 중앙 → 좌상단(60,150) 폭 330px
const place = (s, cx, cy, bx, by) => 'translate('+(cx-bx*s)+','+(cy-by*s)+') scale('+s+')';
const S0 = MODE==='full' ? 0.62 : 860/VB[2];
const S1 = 330/VB[2];
window.setT = function(t){
  // 1) 접시(링)가 12시 방향부터 시계방향으로 그려짐 0.00~0.40s
  const r = easeOut(seg(t,0.0,0.40));
  ring.setAttribute('stroke-dashoffset', C2*(1-r)); ring.style.opacity = r>0?1:0;
  // 2) 잎사귀 숟가락이 회전하며 접시에 '놓임' 0.08~0.50s
  const s = seg(t,0.08,0.50), se = backOut(s);
  $('spoonWrap').setAttribute('transform','translate(500,500) rotate('+(-30*(1-se))+') scale('+(0.6+0.4*se)+') translate(-500,-500)');
  $('spoonWrap').style.opacity = clamp(s*3);
  // 3) 영양 씨앗(노란 점) 톡 0.36~0.56s
  const d = seg(t,0.36,0.56);
  $('seed').setAttribute('r', Math.max(0,40*backOut(d))); $('seed').style.opacity = d>0?1:0;
  // 4) 채널명 페이드 + 상승 0.40~0.80s
  const w1=easeOut(seg(t,0.40,0.70)), w2=easeOut(seg(t,0.48,0.78)), w3=easeOut(seg(t,0.56,0.86));
  $('t1').style.opacity=w1; $('t2').style.opacity=w2; if($('t3')) $('t3').style.opacity=w3;
  $('txt').setAttribute('transform','translate('+(MODE==='full'?0:-60*(1-w1))+','+(MODE==='full'?40*(1-w1):0)+')');
  const lock=$('lock');
  if (MODE==='full') {
    // 5) 1.00~1.25s 살짝 확대되며 페이드아웃 → 본편
    const o = easeInOut(seg(t,1.00,1.25)), sc = S0*(1+0.06*o);
    lock.setAttribute('transform', place(sc, 540, 900, 500, 700));
    lock.style.opacity = 1-o; $('bg').style.opacity = 1-o;
  } else {
    // 5') 0.92~1.35s 축소·이동 → 좌상단 워터마크 자리에 정확히 안착
    const m = easeInOut(seg(t,0.92,1.35));
    const cx0=540, cy0=860, bx0=VB[0]+VB[2]/2, by0=VB[1]+VB[3]/2;
    const sc = S0 + (S1-S0)*m;
    // 시작: 중앙 정렬 / 끝: bbox 좌상단이 (60,150)
    const ex = 60 - VB[0]*S1, ey = 150 - VB[1]*S1;
    const sx = cx0 - bx0*S0, sy = cy0 - by0*S0;
    lock.setAttribute('transform','translate('+(sx+(ex-sx)*m)+','+(sy+(ey-sy)*m)+') scale('+sc+')');
  }
};
window.setT(0);
</script></body></html>`;
  };

  const renderSeq = async (mode, dur, fps, framesDir, pal) => {
    fs.rmSync(framesDir, { recursive: true, force: true }); fs.mkdirSync(framesDir, { recursive: true });
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.setContent(introHTML(mode, pal));
    const n = Math.round(dur * fps);
    for (let i = 0; i <= n; i++) {
      await p.evaluate((t) => window.setT(t), i / fps);
      await p.screenshot({ path: path.join(framesDir, `f${String(i).padStart(3, '0')}.png`), omitBackground: true });
    }
    // 키프레임 스틸
    const keys = mode === 'full' ? [0.12, 0.3, 0.5, 0.7, 0.95, 1.18] : [0.3, 0.6, 0.9, 1.1, 1.2, 1.35];
    const kf = [];
    for (const t of keys) {
      await p.evaluate((t) => window.setT(t), t);
      const f = path.join(framesDir, `key_${t.toFixed(2)}.png`);
      await p.screenshot({ path: f, omitBackground: true }); kf.push({ t, f });
    }
    await p.close();
    return kf;
  };
  const tmp = path.join(require('os').tmpdir(), 'intro_frames');
  const kfFull = await renderSeq('full', 1.3, 30, path.join(tmp, 'full'), undefined);
  const WHITE = { ring: '#FFFFFF', spoon: '#FFFFFF', seed: C.yellow, text: '#FFFFFF', shadow: true };
  const FOREST = { ring: C.sage, spoon: C.forest, seed: C.yellow, text: C.forest, shadow: false };
  const kfOver = await renderSeq('overlay', 1.4, 30, path.join(tmp, 'overlay_white'), WHITE);
  await renderSeq('overlay', 1.4, 30, path.join(tmp, 'overlay_forest'), FOREST);
  fs.writeFileSync(path.join(tmp, 'keys.json'), JSON.stringify({ kfFull, kfOver }));

  // 인트로 대표 프레임(정지 이미지) — 완성 상태
  {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.setContent(introHTML('full'));
    await p.evaluate(() => window.setT(0.95));
    await p.screenshot({ path: path.join(D3, 'intro_main_frame_1080x1920.png') });
    await p.close();
  }

  // 스토리보드 시트
  const storyboard = async (kf, title, sub, out, darkBg) => {
    const b64 = (f) => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>
      @font-face{font-family:P;src:url(${fontData('Bold')});font-weight:700}
      @font-face{font-family:P;src:url(${fontData('Medium')});font-weight:500}
      body{margin:0;background:${C.cream};font-family:P;color:${C.ink};padding:48px 52px}
      h1{font-size:34px;margin:0 0 6px;color:${C.forest}} p{margin:0 0 28px;font-weight:500;color:${C.brown};font-size:18px}
      .row{display:flex;gap:18px}
      .f{width:225px} .f .img{width:225px;height:400px;border-radius:16px;overflow:hidden;background:${darkBg};border:1px solid rgba(46,74,59,.18)}
      .f img{width:225px;height:400px;display:block}
      .f b{display:block;margin-top:12px;font-size:17px;color:${C.forest}} .f span{display:block;font-weight:500;font-size:14px;color:${C.brown};margin-top:3px;line-height:1.4}
    </style></head><body><h1>${title}</h1><p>${sub}</p><div class="row">
    ${kf.map((k) => `<div class="f"><div class="img"><img src="${b64(k.f)}"></div><b>${k.t.toFixed(2)}s</b><span>${k.label}</span></div>`).join('')}
    </div></body></html>`;
    await shot(browser, html, { w: 1500, h: 650, out, scale: 1 });
  };
  const L1 = ['접시(링)가 시계방향으로 그려짐', '잎사귀 숟가락이 회전하며 접시에 놓임', '영양 씨앗(노란 점)이 톡 등장', '채널명이 아래에서 위로 페이드', '완성 — 0.25초 정지(로고 인지)', '살짝 확대되며 사라짐 → 본편'];
  const L2 = ['본편 첫 장면 위에서 접시가 그려짐', '숟가락·씨앗·채널명 등장', '완성 상태 정지', '축소되며 좌상단으로 이동', '워터마크 자리에 안착 직전', '워터마크로 전환 완료(이후 고정)'];
  kfFull.forEach((k, i) => (k.label = L1[i])); kfOver.forEach((k, i) => (k.label = L2[i]));
  await storyboard(kfFull, 'A안 · 풀스크린 브랜드 인트로 (1.25초)', '크림 배경 단독 인트로 — 애니메이션/캐릭터 편, 시리즈 오프닝용', path.join(D3, 'intro_storyboard_A_fullscreen.png'), C.cream);
  await storyboard(kfOver, 'B안 · 오버레이 인트로 → 워터마크 전환 (1.35초) ★권장', '본편 첫 장면(후킹) 위에 겹쳐 재생 — 시청 흐름을 끊지 않고 로고가 워터마크 자리로 이동', path.join(D3, 'intro_storyboard_B_overlay.png'), 'linear-gradient(160deg,#8a7656,#55613f 55%,#262b22)');

  // ===== 컬러 가이드 =====
  {
    const sw = [
      ['Deep Forest Green', C.forest, '메인 · 신뢰/전문성', '25%', '#fff'],
      ['Sage Green', C.sage, '메인 · 건강/자연', '10%', C.ink],
      ['Cream', C.cream, '메인 배경 · 따뜻함', '60%', C.ink],
      ['Warm Beige', C.beige, '보조 · 카드/구획', '(배경 내)', C.ink],
      ['Soft Brown', C.brown, '보조 · 보조 텍스트', '(텍스트)', '#fff'],
      ['Muted Yellow', C.yellow, '포인트 · 강조', '5%', C.ink],
    ];
    const prof8 = prof.replace('<svg ', '<svg width="150" height="150" style="border-radius:50%" ');
    const wm = fs.readFileSync(path.join(D2, 'watermark_color.svg'), 'utf8').replace('<svg ', '<svg width="420" ');
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>
      @font-face{font-family:P;src:url(${fontData('Bold')});font-weight:700}
      @font-face{font-family:P;src:url(${fontData('Medium')});font-weight:500}
      @font-face{font-family:P;src:url(${fontData('ExtraBold')});font-weight:800}
      body{margin:0;width:1600px;height:910px;background:${C.cream};font-family:P;color:${C.ink};box-sizing:border-box;padding:64px 72px}
      .top{display:flex;align-items:center;gap:36px;margin-bottom:46px}
      h1{font-size:44px;font-weight:800;color:${C.forest};margin:0 0 8px} .sub{font-weight:500;color:${C.brown};font-size:19px}
      .grid{display:grid;grid-template-columns:repeat(6,1fr);gap:18px}
      .c{border-radius:18px;height:270px;padding:22px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:flex-end;border:1px solid rgba(0,0,0,.06)}
      .c .n{font-size:20px;font-weight:700} .c .h{font-size:26px;font-weight:800;margin:6px 0 8px;letter-spacing:.02em} .c .r{font-size:14px;font-weight:500;opacity:.85}
      .bar{display:flex;height:46px;border-radius:12px;overflow:hidden;margin-top:40px}
      .bar div{display:flex;align-items:center;padding-left:14px;font-size:15px;font-weight:700}
      .lbl{font-size:16px;font-weight:700;color:${C.forest};margin-top:34px}
    </style></head><body>
      <div class="top">${prof8}<div><h1>Brand Color System</h1><div class="sub">임상영양사의 식탁 · 메인 3색 + 보조 2색 + 포인트 1색</div></div><div style="margin-left:auto">${wm}</div></div>
      <div class="grid">${sw.map(([n, h, r, p, fg]) => `<div class="c" style="background:${h};color:${fg}"><div class="r">${r}</div><div class="n">${n}</div><div class="h">${h}</div><div class="r">사용 비율 ${p}</div></div>`).join('')}</div>
      <div class="lbl">권장 사용 비율 — 60 : 25 : 10 : 5</div>
      <div class="bar"><div style="flex:60;background:${C.cream};border:1px solid rgba(0,0,0,.08);border-radius:12px 0 0 12px">Cream 60</div><div style="flex:25;background:${C.forest};color:#fff">Forest 25</div><div style="flex:10;background:${C.sage}">Sage 10</div><div style="flex:5;background:${C.yellow}">5</div></div>
      <div class="lbl">Typography — Pretendard (SIL OFL · 상업적 무료)</div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin-top:14px">
        <div style="background:#fff;border-radius:16px;padding:22px 24px"><div style="font-size:14px;color:${C.brown};font-weight:500">로고 · SemiBold + ExtraBold</div><div style="font-size:38px;font-weight:800;color:${C.forest};margin-top:10px;letter-spacing:-.02em"><span style="font-weight:600">임상영양사의</span> 식탁</div></div>
        <div style="background:#3d4a3f;border-radius:16px;padding:22px 24px"><div style="font-size:14px;color:#d9dfd4;font-weight:500">일반 자막 · Bold, 흰색 + 외곽 그림자</div><div style="font-size:32px;font-weight:700;color:#fff;margin-top:12px;text-shadow:0 2px 6px rgba(0,0,0,.6)">시금치는 데쳐 먹어야 좋아요</div></div>
        <div style="background:#3d4a3f;border-radius:16px;padding:22px 24px"><div style="font-size:14px;color:#d9dfd4;font-weight:500">강조 자막 · ExtraBold, 크림 박스</div><div style="margin-top:10px"><span style="font-size:32px;font-weight:800;color:${C.forest};background:${C.cream};padding:4px 14px;border-radius:10px">철분 <span style="color:#fff;background:${C.forest};padding:0 8px;border-radius:6px">2배</span> 흡수</span></div></div>
      </div>
    </body></html>`;
    await shot(browser, html, { w: 1600, h: 910, out: path.join(D4, 'brand_color_guide.png'), scale: 1 });
  }

  await browser.close();
  console.log('done', wmVB);
})();
