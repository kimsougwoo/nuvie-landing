/* 네이버 광고 전환 추적 (wcs.trans) — 2026-12-03
 *
 * 원칙
 *  - 키(네이버공통키 s_1fb7c6daf93, 2026-12-04 광고센터 도구>전환 추적 관리에서 확인)를 기본값으로 둔다.
 *    window.NUVIE_NA_KEY 가 있으면 그 값이 우선. 클라이언트 추적 키라 공개 JS에 두는 것이 정상이다.
 *  - 네이버 전환 스크립트는 사이트당 1종만. 여기서는 신 스크립트(trans)만 쓴다.
 *  - 같은 행동은 세션당 1회만 전송(새로고침 중복 집계 방지).
 *  - 예약 «완료»는 아워플레이스에서 일어나므로 여기서 보내지 않는다.
 *    우리가 측정하는 것은 «예약 버튼 클릭·전화·길찾기·문의·콘텐츠 열람»까지다.
 */
(function () {
  'use strict';
  var KEY = window.NUVIE_NA_KEY || 's_1fb7c6daf93';
  if (!KEY) return;

  var sent = {};
  function once(name) {
    if (sent[name]) return false;
    sent[name] = true;
    try {
      var k = 'na_conv_' + name;
      if (sessionStorage.getItem(k)) return false;
      sessionStorage.setItem(k, '1');
    } catch (e) { /* storage 차단 시 메모리 기준 */ }
    return true;
  }

  function send(type, extra) {
    if (!window.wcs || typeof window.wcs.trans !== 'function') return;
    if (!once(type + ':' + ((extra && extra.id) || ''))) return;
    var conv = { type: type };
    if (extra && extra.id) conv.id = String(extra.id);
    if (extra && extra.value) conv.value = Number(extra.value);
    try { window.wcs.trans(conv); } catch (e) { /* 계측 실패가 페이지를 막지 않는다 */ }
  }

  function boot() {
    if (!window.wcs) return;
    if (!window.wcs_add) window.wcs_add = {};
    window.wcs_add.wa = KEY;
    // 네이버 가이드(2.2 (3)): 쿠키 도메인은 «최상위 도메인»을 넣는다. hostname 을 넣으면
    // www 전용 쿠키가 되어 다른 하위 호스트로 넘어갈 때 유입정보가 끊긴다.
    try { window.wcs.inflow('nuviestudio.com'); } catch (e) {}
    try { window.wcs_do(); } catch (e) {}
    bind();
    var p = location.pathname.replace(/\/+$/, '') || '/';
    if (p !== '/' && p !== '/privacy' && p !== '/props' && p !== '/price-guide') {
      send('view_content', { id: p });
    }
  }

  function bind() {
    document.addEventListener('click', function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest('a,button') : null;
      if (!a) return;
      var href = (a.getAttribute('href') || '').toLowerCase();
      var id = a.getAttribute('data-book') || a.id || '';
      if (href.indexOf('hourplace') > -1 || a.hasAttribute('data-book') || a.id === 'book-side') {
        // 2026-12-08: 네이버 전환 이벤트 타입은 정해진 24종 + custom001~010 만 유효하다.
        //   종전 'reserve_click' 은 정의에 없는 이름이라 보고서에 잡히지 않는다(전환 검수도 통과 불가).
        // 2026-12-10 (네이버 공식 가이드 재확인): 비커머스 기본 세트는 **lead + custom** 이다.
        //   custom 은 lead 를 «대신»하는 지표가 아니라 구분용이라, 문의·예약 의사 시점에는 둘 다 보낸다.
        //   (종전엔 custom001 만 보내 대표 전환(lead)이 비어 있었다.)
        // 2026-12-10 실측: 버튼마다 id 를 다르게 보내면 같은 세션에서 두 번째 클릭이 네이버에서
        //   `duplicate_custom001` 로 강등돼 집계되지 않는다. 의도는 «예약 의사 1회»이므로
        //   id 를 고정해 세션당 한 번만 보낸다.
        send('lead', { id: 'reserve' });
        send('custom001', { id: 'reserve' });
      } else if (href.indexOf('tel:') === 0) {
        send('call', { id: 'tel' });
      } else if (href.indexOf('map.naver') > -1 || href.indexOf('naver.me') > -1 || href.indexOf('maps.app') > -1) {
        send('location', { id: 'map' });
      } else if (href.indexOf('kakao') > -1 || href.indexOf('pf.kakao') > -1) {
        send('inquiry', { id: 'kakao' });
      }
    }, { capture: true, passive: true });
  }

  var s = document.createElement('script');
  s.src = '//wcs.naver.net/wcslog.js';
  s.async = true;
  s.onload = boot;
  s.onerror = function () { /* 광고 차단·네트워크 실패 시 조용히 넘어간다 */ };
  document.head.appendChild(s);
})();
