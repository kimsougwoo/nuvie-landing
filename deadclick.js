/* 죽은 클릭 계측 (2026-12-08 대표 승인)
 *
 * 왜: Clarity 는 «죽은 클릭 11.69%»까지만 보여주고 **어느 요소인지**는 캔버스라 알 수 없다.
 *     실제로 눌렀는데 아무 반응이 없는 요소를 우리가 직접 기록해 3일 안에 특정한다.
 *
 * 원칙
 *  - 링크·버튼·입력 등 «누르면 뭔가 되는» 요소는 대상이 아니다(그건 정상 클릭).
 *  - 세션당 같은 요소는 1회만 보낸다(새로고침 중복 방지).
 *  - GA4 가 없으면(로컬·차단 환경) 아무 것도 하지 않는다. 사이트 동작은 건드리지 않는다.
 */
(function () {
  'use strict';
  if (window.__NUVIE_LOCAL__) return;

  var INTERACTIVE = 'a,button,input,select,textarea,label,summary,[role="button"],[role="link"],[contenteditable="true"],[onclick]';
  var sent = {};

  function key(el) {
    var cls = (el.className && String(el.className).trim().split(/\s+/)[0]) || '';
    var txt = (el.textContent || '').trim().slice(0, 24);
    return el.tagName + '|' + (el.id || '') + '|' + cls + '|' + txt;
  }

  function label(el) {
    var cls = (el.className && String(el.className).trim().split(/\s+/).slice(0, 2).join('.')) || '';
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (cls ? '.' + cls : '');
  }

  function report(ev) {
    var el = ev.target;
    if (!el || el.nodeType !== 1) return;
    if (el.closest && el.closest(INTERACTIVE)) return;
    // 2026-12-10 실측: 달력 셀(#calGrid .cell)은 위임 핸들러로 «날짜 상세»가 열리는데
    //   태그가 DIV 라 여기서 죽은 클릭으로 잡혔다(GA4 12/1~10 «/» 14건 = 대부분 이것).
    //   실제로는 반응하는 클릭이므로 계측에서 뺀다 — 죽은 클릭 수치가 부풀면 우선순위를 흐린다.
    if (el.closest && (el.closest('#calGrid') || el.closest('[data-datekey]') || el.closest('[data-cont]'))) return;
    // 사진 확대(lightbox.js)가 붙은 이미지는 이제 «반응하는 클릭»이다.
    if (el.dataset && el.dataset.zoom === '1') return;
    var k = key(el);
    if (sent[k]) return;
    sent[k] = 1;
    try {
      if (sessionStorage.getItem('dc_' + k)) return;
      sessionStorage.setItem('dc_' + k, '1');
    } catch (e) { /* 저장 차단 시 메모리 기준 */ }
    if (typeof window.gtag !== 'function' || window.__NUVIE_LOCAL__) return;
    var doc = document.documentElement;
    var x = Math.round((ev.clientX / (window.innerWidth || 1)) * 100);
    var y = Math.round(((ev.clientY + window.pageYOffset) / (doc.scrollHeight || 1)) * 100);
    try {
      window.gtag('event', 'ux_dead_click', {
        transport_type: 'beacon',
        el: label(el).slice(0, 60),
        txt: (el.textContent || '').trim().slice(0, 30),
        x: x,
        y: y,
        page: location.pathname
      });
    } catch (e) { /* 계측 실패가 페이지를 막지 않는다 */ }
  }

  document.addEventListener('click', report, { capture: true, passive: true });
})();
