/**
 * Shared viewer — /share?token=...
 * 서버에서 받은 토큰으로 혜택 보기 전용 페이지.
 */
const Viewer = (() => {
  const $ = (s, p = document) => p.querySelector(s);
  const $$ = (s, p = document) => [...p.querySelectorAll(s)];

  async function load(token) {
    $('#share-loading').style.display = 'block';
    $('#share-result').style.display = 'none';
    $('#share-empty').style.display = 'none';
    $('#share-error-bad').style.display = 'none';

    try {
      const resp = await fetch(`/api/share/${encodeURIComponent(token)}`);
      if (!resp.ok) throw new Error(resp.status);
      const data = await resp.json();

      $('#share-profile').textContent = `프로필: 만 ${data.profile.age}세 | ${data.profile.region} | ${data.profile.household} | ${data.job || '무직'}`;

      const active = data.benefits.filter(b => !b.is_expired);
      $('#s-count').textContent = data.count;
      $('#share-badge').style.display = 'block';

      renderList($('#share-list'), active);

      $('#share-result').style.display = 'block';
    } catch (err) {
      $('#share-loading').style.display = 'none';
      if (err.message === '400') {
        $('#share-empty').style.display = 'block';
      } else {
        $('#share-error-bad').style.display = 'block';
      }
    }
  }

  function renderList(container, benefits) {
    container.innerHTML = '';
    benefits.forEach((b, i) => {
      const card = document.createElement('div');
      card.className = 'benefit-card' + (b.is_urgent ? ' urgent' : '');
      const badgeHtml = [b.is_expired ? '<span class="badge badge-expired">이미 마감</span>' : '',
        b.is_urgent ? `<span class="badge badge-urgent">⚠️ ${esc(b.deadline_note)}</span>` : '',
        b.support_type ? `<span class="badge badge-type">${esc(b.support_type)}</span>` : ''
      ].filter(Boolean).join('');

      card.innerHTML = `
        <div class="benefit-header"><span class="benefit-name">${i + 1}. ${esc(b.name)}</span></div>
        <div class="benefit-agency">${esc(b.agency)}</div>
        <div class="benefit-amount">${esc(b.amount)}</div>
        <div class="benefit-meta">대상조건: ${esc(b.income_criteria || '대상 조건 확인 필요')}</div>
        <div style="margin-bottom:4px;">${badgeHtml}</div>
        ${b.apply_url ? `<a href="${esc(b.apply_url)}" target="_blank" rel="noopener" class="benefit-link">공식 사이트에서 신청하기 →</a>` : ''}
        ${b.contact ? `<div class="benefit-contact">문의: ${esc(b.contact)}</div>` : ''}
      `;
      container.appendChild(card);
    });
  }

  function esc(str) {
    const d = document.createElement('div');
    d.textContent = str;
    return d.innerHTML;
  }

  return { load };
})();

// Init on page load
(function() {
  const params = new URLSearchParams(location.search);
  const token = params.get('token');
  if (token) Viewer.load(token);
})();
