/* 画面の色(テーマ)を、描く前に決める。標準 / ライト / ダーク。選んだものはこのブラウザに覚える */
(function () {
  var t = null;
  try { t = localStorage.getItem('vfse-theme'); } catch (e) { /* 覚えられないブラウザ */ }
  if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
})();
