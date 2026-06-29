/**
 * GovPay-Zip — 프론트엔드 앱 (IIFE)
 * - 프로필 폼 탐색, 제출, 결과 렌더, 화면 전환
 */
const app = (() => {
  const $ = (s, p = document) => p.querySelector(s);
  const ageEl = $('#f-birth');
  const ageLabel = $('#lbl-age');

  // ─── Screen navigation ─────────────────────────────────────────────────────
  function showScreen(name) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    $('#s-' + name).classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // ─── Age badge ─────────────────────────────────────────────────────────────
  function updateAgeBadge() {
    const by = parseInt(ageEl.value);
    if (!by) { ageLabel.style.display = 'none'; return; }
    const age = new Date().getFullYear() - by;
    ageLabel.textContent = '만 ' + age + '세입니다';
    ageLabel.style.display = 'inline-block';
  }
  ageEl.addEventListener('input', updateAgeBadge);
  updateAgeBadge();

  // ─── Submit profile ────────────────────────────────────────────────────────
  async function submitProfile(e) {
    e.preventDefault();
    const region = $('#f-region').value.trim();
    const household = $('#f-household').value.trim();
    const job = $('#f-job').value.trim();
    let income = null;
    const _income = $('#f-income').value.trim();
    if (_income) { income = parseFloat(_income); if (isNaN(income)) income = null; }

    if (!region || !household || !job) {
      showToast('모두 입력해 주세요.', 'error');
      return;
    }

    $('#result-content').style.display = 'none';
    $('#result-empty').style.display = 'none';
    $('#result-loading').style.display = 'block';

    try {
      const by = parseInt(ageEl.value) || 1992;
      const age = new Date().getFullYear() - by;

      const resp = await fetch('/api/match', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          age: age,
          birth_year: by,
          region_raw: region,
          household_raw: household,
          job_raw: job,
          income: income,
        }),
      });
      if (!resp.ok) throw new Error(resp.status);
      const data = await resp.json();

      $('#result-loading').style.display = 'none';
      $('#result-content').style.display = 'block';

      $('#r-count').textContent = data.count;

      renderList($('#benefits-list'), data.benefits.filter(b => !b.is_expired));

    } catch (err) {
      $('#result-loading').style.display = 'none';
      $('#result-empty').style.display = 'block';
    }
  }

  // ─── Render benefit list ───────────────────────────────────────────────────
  function renderList(container, benefits) {
    container.innerHTML = '';
    if (!benefits.length) {
      container.innerHTML = '<div class="empty-state"><span class="empty-icon">🔍</span><h3>조건에 맞는 혜택이 없습니다</h3><p>다른 프로필을 시도해 보세요</p></div>';
      return;
    }

    benefits.forEach((b, i) => {
      const card = document.createElement('div');
      card.className = 'benefit-card' + (b.is_urgent ? ' urgent' : '');
      const badges = [];
      if (b.is_expired) badges.push('<span class="badge badge-expired">이미 마감</span>');
      if (b.is_urgent) badges.push('<span class="badge badge-urgent">⚠️ ' + esc(b.deadline_note) + '</span>');
      if (b.support_type) badges.push('<span class="badge badge-type">' + esc(b.support_type) + '</span>');

      card.innerHTML = `
        <div class="benefit-header"><span class="benefit-name">${i + 1}. ${esc(b.name)}</span></div>
        <div class="benefit-agency">${esc(b.agency)}</div>
        <div class="benefit-amount">${esc(b.amount || '금액 확인 필요')}</div>
        <div class="benefit-meta">대상조건: ${esc(b.income_criteria || '대상 조건 확인 필요')}</div>
        <div style="margin-bottom:4px;">${badges.join('')}</div>
        ${b.apply_url ? '<div class="benefit-action"><a href="' + esc(b.apply_url) + '" target="_blank" rel="noopener" class="benefit-link">공식 사이트에서 신청하기 →</a></div>' : ''}
        ${b.contact ? '<div class="benefit-contact">문의: ' + esc(b.contact) + '</div>' : ''}
      `;
      container.appendChild(card);
    });
  }

  // ─── Toast ────────────────────────────────────────────────────────────────
  function showToast(msg, type = 'error') {
    let t = $('#toast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'toast';
      t.className = 'toast toast-' + type;
      t.style.cssText = 'position:fixed;bottom:20px;right:20px;padding:14px 20px;border-radius:8px;font-size:14px;font-weight:500;z-index:999;display:none;background:' + (type === 'error' ? '#dc3545' : '#28a745') + ';color:#fff;';
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.style.display = 'block';
    clearTimeout(t._hideTimeout);
    t._hideTimeout = setTimeout(() => { t.style.display = 'none'; }, 3500);
  }

  function esc(str) {
    const d = document.createElement('div');
    d.textContent = str;
    return d.innerHTML;
  }

  return {
    showScreen,
    submitProfile,
    updateAgeBadge,
  };
})();
