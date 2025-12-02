(function (window) {
  const TITLES = [
    { name: 'Novice Seeker', minXP: 0 },
    { name: 'Realm Explorer', minXP: 800 },
    { name: 'Lore Vanguard', minXP: 2000 },
    { name: 'Master of Realities', minXP: 3500 }
  ];

  function getTitleForXP(xp) {
    if (!Array.isArray(TITLES) || !TITLES.length) return 'Explorer';
    return TITLES.filter(t => xp >= t.minXP).pop().name;
  }

  function formatNumber(n) {
    if (typeof n !== 'number') return '0';
    return n.toLocaleString();
  }

  function getQueryParams() {
    const params = {};
    window.location.search.replace(/^\?/, '').split('&').forEach(p => {
      if (!p) return;
      const [k, v] = p.split('=');
      params[decodeURIComponent(k)] = decodeURIComponent(v || '');
    });
    return params;
  }

  window.Game = {
    TITLES,
    getTitleForXP,
    formatNumber,
    getQueryParams
  };
})(window);



