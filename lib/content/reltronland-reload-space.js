// Keep the native scroll surface available while the static article is hidden
// behind the loading boundary. The browser still owns the reading position.
export const reltronlandReloadSpace = String.raw`(() => {
  const route = '/factions/reltronland';
  const articleId = 'archive-article-body-factions-reltronland';
  const storageKey = 'reltroner:reltronland-fragment-reload';
  const currentUrl = () => location.pathname + location.search + location.hash;
  const visibleArticleMain = () => document.getElementById(articleId)?.closest('main');

  // Evaluate the current path on departure so client-side arrivals work too.
  addEventListener('pagehide', () => {
    if (location.pathname !== route) return;
    try {
      sessionStorage.removeItem(storageKey);
      const main = visibleArticleMain();
      const target = location.hash ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
      if (!main || !target?.matches('h1,h2,h3,h4,h5,h6') || !main.contains(target)) return;
      const height = Math.ceil(main.getBoundingClientRect().height);
      sessionStorage.setItem(storageKey, JSON.stringify({url:currentUrl(),height,width:innerWidth}));
    } catch { /* Some browser settings disable session storage. */ }
  });

  if (location.pathname !== route || !location.hash || history.scrollRestoration !== 'auto' ||
      performance.getEntriesByType('navigation')[0]?.type !== 'reload') return;

  let previous;
  try {
    previous = JSON.parse(sessionStorage.getItem(storageKey));
    sessionStorage.removeItem(storageKey);
  } catch { return; }
  if (previous?.url !== currentUrl() || previous.width !== innerWidth ||
      !Number.isSafeInteger(previous.height) || previous.height <= 0) return;

  const reserve = document.createElement('style');
  reserve.textContent = '#main-content{min-height:' + previous.height + 'px}';
  document.head.append(reserve);

  const observer = new MutationObserver(() => {
    if (visibleArticleMain()) release();
  });
  function release() {
    observer.disconnect();
    reserve.remove();
    clearTimeout(deadline);
    removeEventListener('pagehide', release);
  }

  // The deadline only cleans up an incomplete streamed response.
  const deadline = setTimeout(release, 15000);
  addEventListener('pagehide', release, {once:true});
  observer.observe(document, {childList:true,subtree:true});
})();`;
