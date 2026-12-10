// Filters for a product page. The page works without this script; it only hides slabs.
{
  const grid = document.getElementById('grid');
  const tiers = document.getElementById('tiers');
  const q = document.getElementById('fQ');
  const st = document.getElementById('fStat');
  const empty = document.getElementById('noMatch');
  if (grid && tiers) {
    let tier = 'all';
    const slabs = [...grid.querySelectorAll('.slab')];
    const apply = () => {
      const term = q.value.trim().toLowerCase(), s = st.value;
      let shown = 0;
      for (const el of slabs) {
        const ok = (tier === 'all' || el.dataset.tier === tier) &&
          (!term || el.dataset.text.includes(term)) &&
          (!s || (s === 'open' ? el.dataset.state === 'open' : el.dataset.state !== 'open'));
        el.hidden = !ok; if (ok) shown++;
      }
      empty.hidden = shown > 0;
    };
    tiers.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      tier = b.dataset.t;
      for (const x of tiers.children) x.setAttribute('aria-pressed', x === b);
      apply();
    });
    q.addEventListener('input', apply);
    st.addEventListener('change', apply);
    // Clicking a wall tile clears filters so the slab is visible.
    document.getElementById('wall')?.addEventListener('click', () => {
      tier = 'all'; q.value = ''; st.value = '';
      for (const x of tiers.children) x.setAttribute('aria-pressed', x.dataset.t === 'all');
      apply();
    });
  }
  const rdOnly = document.getElementById('rdOnly');
  rdOnly?.addEventListener('change', () => {
    for (const tr of document.querySelectorAll('#rdTable tbody tr')) tr.hidden = rdOnly.checked && tr.dataset.state === 'open';
  });
  // Show "last checked" in the visitor's own time zone.
  for (const t of document.querySelectorAll('time[data-local]')) {
    const d = new Date(t.getAttribute('datetime'));
    if (!isNaN(d)) t.textContent = d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
  }
}
