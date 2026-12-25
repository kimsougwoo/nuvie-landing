/* 사진 확대 보기 (2026-12-10 대표 승인)
 *
 * 왜: GA4 ux_dead_click 실측(12/1~10) — /a 12건·/props 4건이 «사진을 눌렀는데 아무 일도 없음».
 *     사진은 원래 눌러 보는 물건이라, 누르면 원본 크기로 띄운다.
 *
 * 원칙
 *  - 링크(<a>) 안의 이미지는 건드리지 않는다 — 그건 이동이 목적이다.
 *  - 화면에 큰 사진(폭 200px 이상)만 대상. 아이콘·로고·장식은 제외.
 *  - 스크립트가 없거나 실패하면 페이지는 지금과 똑같이 동작한다(점진적 향상).
 *  - 확대된 이미지에는 data-zoom="1" 을 붙여 죽은 클릭 계측에서 뺀다(이제 반응하는 클릭).
 */
(function () {
  'use strict';
  if (window.__NUVIE_LOCAL__) return;

  var MIN_W = 200;
  var OVERLAY_ID = 'nvPhotoZoom';

  function big(el) {
    var r = el.getBoundingClientRect();
    return r.width >= MIN_W && r.height >= 120;
  }

  function enhance(img) {
    if (!img || img.dataset.zoom === '1') return;
    if (img.closest && img.closest('a')) return;          // 링크는 그대로
    if (img.closest && (img.closest('.gal') || img.closest('.mgal'))) return; // 룸·홈 갤러리 전용 라이트박스
    if (img.getAttribute('role') === 'button') return;    // site.js·인라인 라이트박스가 이미 처리
    if (img.getAttribute('aria-hidden') === 'true') return;
    if (!big(img)) return;
    img.dataset.zoom = '1';
    img.style.cursor = 'zoom-in';
  }

  function enhanceSetup() {
    var figs = document.querySelectorAll('figure.setup-item');
    for (var i = 0; i < figs.length; i++) {
      var fig = figs[i];
      if (fig.dataset.setupZoom === '1') continue;
      var im = fig.querySelector('img');
      if (!im) continue;
      fig.dataset.setupZoom = '1';
      fig.setAttribute('role', 'button');
      fig.setAttribute('tabindex', '0');
      fig.setAttribute('aria-label', (im.alt || '배경 세팅') + ' 크게 보기');
      fig.style.cursor = 'zoom-in';
      (function (img) {
        fig.addEventListener('keydown', function (ev) {
          if (ev.key === 'Enter' || ev.key === ' ') {
            ev.preventDefault();
            open(img.currentSrc || img.src, img.alt);
          }
        });
      })(im);
    }
  }

  function enhanceAll() {
    enhanceSetup();
    var imgs = document.images || [];
    for (var i = 0; i < imgs.length; i++) enhance(imgs[i]);
  }

  function overlay() {
    var el = document.getElementById(OVERLAY_ID);
    if (el) return el;
    el = document.createElement('div');
    el.id = OVERLAY_ID;
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-modal', 'true');
    el.setAttribute('aria-label', '사진 크게 보기');
    el.style.cssText = 'position:fixed;inset:0;z-index:2147483000;display:none;align-items:center;justify-content:center;' +
      'background:rgba(0,0,0,.9);cursor:zoom-out;padding:16px;-webkit-tap-highlight-color:transparent';
    var pic = document.createElement('img');
    pic.alt = '';
    pic.style.cssText = 'max-width:100%;max-height:100%;border-radius:4px;box-shadow:0 8px 40px rgba(0,0,0,.6)';
    pic.id = OVERLAY_ID + 'Img';
    el.appendChild(pic);
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.setAttribute('aria-label', '닫기');
    btn.textContent = '×';
    btn.style.cssText = 'position:absolute;top:12px;right:14px;width:44px;height:44px;border:1px solid rgba(255,255,255,.5);' +
      'background:rgba(0,0,0,.45);color:#fff;font-size:26px;line-height:1;border-radius:50%;cursor:pointer;padding:0';
    el.appendChild(btn);
    el.addEventListener('click', close);
    document.body.appendChild(el);
    return el;
  }

  function open(src, alt) {
    var el = overlay();
    var pic = document.getElementById(OVERLAY_ID + 'Img');
    pic.src = src;
    pic.alt = alt || '';
    el.style.display = 'flex';
    document.documentElement.style.overflow = 'hidden';
    if (el.querySelector('button')) el.querySelector('button').focus();
  }

  function close() {
    var el = document.getElementById(OVERLAY_ID);
    if (!el) return;
    el.style.display = 'none';
    var pic = document.getElementById(OVERLAY_ID + 'Img');
    if (pic) pic.removeAttribute('src');
    document.documentElement.style.overflow = '';
  }

  document.addEventListener('click', function (ev) {
    var el = ev.target;
    var setupFig = el && el.closest ? el.closest('figure.setup-item') : null;
    if (setupFig) {
      var sim = setupFig.querySelector('img');
      if (sim) {
        ev.preventDefault();
        open(sim.currentSrc || sim.src, sim.alt);
        return;
      }
    }
    if (!el || el.tagName !== 'IMG' || el.dataset.zoom !== '1') return;
    var src = el.currentSrc || el.src;
    if (!src) return;
    ev.preventDefault();
    open(src, el.alt);
  }, { capture: true, passive: false });

  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') close();
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enhanceAll);
  } else {
    enhanceAll();
  }
  // 사진이 나중에 붙는 화면(예약현황 등)도 따라잡는다 — 가벼운 재확인 1회.
  window.addEventListener('load', enhanceAll);
})();
