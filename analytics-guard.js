/* 로컬 테스트 트래픽 차단 (2026-12-08 대표 승인)
 *
 * 왜: 내 PC 에서 연 페이지(http://127.0.0.1/a.html 등)가 실제와 같은 계측 스크립트를 실어
 *     GA4·메타 픽셀·네이버 전환·Clarity 로 전송됐다. Clarity 30일 실측에 localhost 방문이
 *     105회 섞여 세션·죽은 클릭·예약 클릭 비율이 전부 왜곡됐다(예약 클릭 −50% 판정의 전제 오염).
 *
 * 원칙: 실제 도메인에서는 아무 것도 바꾸지 않는다. 로컬 호스트에서만 (1) 계측 전역을 no-op 로
 *       덮고 (2) 계측 스크립트의 <head> 삽입을 막는다. 사이트 동작·버튼·예약 링크는 그대로다.
 */
(function () {
  var host = (location.hostname || '').toLowerCase();
  var local = host === 'localhost' || host === '127.0.0.1' || host === '0.0.0.0'
    || host === '::1' || host === '[::1]' || location.protocol === 'file:';
  if (!local) return;

  window.__NUVIE_LOCAL__ = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () {};
  window.fbq = function () {};
  window.clarity = function () {};
  window.wcs = window.wcs || {};
  window.wcs_add = window.wcs_add || {};

  var BLOCK = /clarity\.ms|connect\.facebook\.net|googletagmanager\.com|google-analytics\.com|wcs\.naver\.net|wcs\.naver\.com/i;
  var head = document.head || document.getElementsByTagName('head')[0];
  if (!head || !head.appendChild) return;
  var original = head.appendChild.bind(head);
  head.appendChild = function (node) {
    try {
      if (node && node.tagName === 'SCRIPT' && BLOCK.test(node.src || '')) {
        return node;                       // 계측 스크립트는 붙이지 않는다(네트워크 요청 0)
      }
    } catch (e) { /* 판정 실패 시 원래대로 붙인다 */ }
    return original(node);
  };
})();
