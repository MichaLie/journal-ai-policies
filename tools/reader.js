// Use the page's actual rule rows and evidence. Also works with a downloaded HTML file.
(function () {
  'use strict';
  const form = document.querySelector('[data-lookup]');
  if (!form) return;
  const get = id => document.getElementById(id);
  const field = get('q-top'), axis = get('activity'), scope = get('population');
  const results = get('results'), count = get('match-count');
  const groups = {
    publishers: ['publisher', 'imprint'], journals: ['journal'],
    combined: ['publisher', 'imprint', 'journal'], funders: ['funder'],
    standards: ['normative_body', 'national_body'], preprints: ['preprint_server']
  };
  const names = new Map(Array.from(axis.options, o => [o.value, o.textContent]));
  const normal = text => text.trim().toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/&/g, 'and').replace(/[^a-z0-9]/g, '');
  const orgs = Array.from(get('org-list').options, option => {
    const {id, type} = option.dataset;
    const directory = get(id);
    const policies = new Map(Array.from(directory.querySelectorAll('.rt-c'), cell =>
      [cell.dataset.axis, {cell, evidence: get('evidence-' + id + '-' + cell.dataset.axis)}]));
    return {id, type, name: option.value, policies, parent: option.dataset.parent,
      related: option.dataset.related.split(' ').filter(Boolean),
      keys: [option.value, id].map(normal)};
  });
  const element = (tag, text, cls) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  function link(text, href) {
    const el = element('a', text);
    el.href = href;
    return el;
  }
  function button(text, fn) {
    const el = element('button', text);
    el.type = 'button';
    el.addEventListener('click', fn);
    return el;
  }
  function single(org) {
    field.value = org.name;
    change(true);
    field.focus();
  }
  function showEvidence(target, rule, focused) {
    const quotes = rule.evidence ? Array.from(rule.evidence.querySelectorAll('blockquote')) : [];
    if (!quotes.length) return;
    if (focused) {
      const first = rule.cell.dataset.conflict ? 2 : 1;
      quotes.splice(0, first).forEach(q => target.append(q.cloneNode(true)));
    }
    if (quotes.length) {
      const more = element('details', '', 'wording');
      const n = quotes.length;
      more.append(element('summary', 'Read ' + n + (focused ? ' more' : '') +
        (n === 1 ? ' quotation' : ' quotations')));
      quotes.forEach(q => more.append(q.cloneNode(true)));
      target.append(more);
    }
  }
  function row(org, key, alone, focused) {
    const item = element('article', '', 'finding');
    const label = element('div', '', 'row-title');
    const title = element('h3');
    if (alone) title.textContent = names.get(key);
    else title.append(button(org.name, () => single(org)));
    label.append(title);
    if (!alone) label.append(element('span', org.type.replaceAll('_', ' ')));
    const copy = element('div', '', 'rule-copy');
    const rule = org.policies.get(key);
    if (!rule) {
      copy.append(element('p', 'Not assessed here. Check the original instructions.'));
    } else {
      const {permission, disclosure, locations, pending, checked} = rule.cell.dataset;
      const decision = element('p', '', 'decision');
      const use = {permitted: 'Permitted', permitted_with_conditions: 'Conditions apply',
        prohibited: 'Prohibited', discouraged: 'Discouraged', not_addressed: 'No permission rule stated'};
      const declare = {required: 'Disclosure required', encouraged: 'Disclosure encouraged',
        not_required: 'Disclosure exemption', not_addressed: 'Disclosure not stated'};
      decision.append(element('strong', rule.cell.dataset.permissionLabel || use[permission], permission),
                      document.createTextNode(' · ' + (rule.cell.dataset.disclosureLabel || declare[disclosure])));
      if (rule.cell.dataset.conflict) decision.append(element('strong', ' · Sources disagree', 'conflicting'));
      copy.append(decision);
      if (rule.cell.textContent) copy.append(element('p', rule.cell.textContent));
      if (locations) copy.append(element('p', 'Disclosure location · ' + locations, 'places-line'));
      const dates = rule.cell.dataset.web ? 'Web text matched · direct check pending' : pending ? 'Live check incomplete · previous evidence' + (checked ? ' from ' + checked : '') :
        (checked ? 'Source checked ' + checked : 'Check the source date');
      label.append(element('span', dates, pending || rule.cell.dataset.web ? 'unresolved' : ''));
      showEvidence(copy, rule, focused);
    }
    label.append(link('Sources', '#' + org.id));
    if (alone) {
      label.append(button('Compare this activity', () => {
        axis.value = key;
        field.value = '';
        if (!scope.value) scope.value = Object.keys(groups).find(g => groups[g].includes(org.type)) || '';
        change(true);
        axis.focus();
      }));
    }
    item.append(label, copy);
    results.append(item);
  }
  let timer;
  function render() {
    const key = axis.value, group = groups[scope.value], q = normal(field.value);
    const active = Boolean(key || scope.value || field.value.trim());
    get('examples').hidden = active;
    get('scope').hidden = active;
    get('reset').hidden = !active;
    results.replaceChildren();
    clearTimeout(timer);
    if (!active) { count.textContent = ''; return; }
    const pool = orgs.filter(o => !group || group.includes(o.type));
    const exact = q && pool.find(o => o.keys.includes(q));
    const found = exact ? [exact] : pool.filter(o => !field.value.trim() ||
      (q && o.keys.some(k => k.includes(q))));
    let note;
    if (!found.length) {
      note = 'No match in this selection. An unlisted journal has not been assessed. ' +
        'Search for its publisher and check the journal’s own requirements.';
      const latest = Array.from(document.querySelectorAll('[data-upcoming]'))
        .find(item => normal(item.querySelector('h3').textContent) === q);
      if (latest) {
        note = 'Upcoming policy. This journal is outside the current comparison.';
        results.append(latest.cloneNode(true));
      }
      results.append(element('p', note, 'empty'));
      if (group) results.append(button('Search all organisations', () => { scope.value = ''; change(true); }));
    } else if (found.length === 1 && (!field.value.trim() || exact)) {
      const org = found[0];
      const heading = element('div', '', 'answer-head');
      heading.append(element('h2', org.name), link('Full record', '#' + org.id));
      results.append(heading);
      const publisher = orgs.find(o => o.id === org.parent);
      if (publisher) {
        const parent = element('p', 'Publisher policy · ', 'scope-note');
        parent.append(button(publisher.name, () => { scope.value = ''; single(publisher); }));
        results.append(parent);
      }
      for (const id of org.related) {
        const related = orgs.find(o => o.id === id);
        if (!related) continue;
        const note = element('p', 'Related policy · ', 'scope-note');
        note.append(button(related.name, () => { scope.value = ''; single(related); }));
        results.append(note);
      }
      if (['publisher', 'imprint'].includes(org.type)) {
        const children = orgs.filter(o => o.parent === org.id);
        const info = element('p', 'Publisher policy. Check the journal’s own rules.', 'scope-note');
        if (children.length) {
          info.append(' Separate records · ');
          children.forEach((child, i) => {
            if (i) info.append(' · ');
            info.append(button(child.name, () => { scope.value = ''; single(child); }));
          });
        }
        results.append(info);
      }
      note = org.name + ' · ' + (key ? names.get(key) : org.policies.size + ' assessed activities');
      if (key) row(org, key, true, true);
      else if (org.policies.size) org.policies.forEach((_, k) => row(org, k, true, false));
      else results.append(element('p', 'No activities assessed. See the organisation’s own source.'));
    } else if (!key) {
      note = found.length + ' matching organisations. Choose one or select an activity to compare.';
      results.append(element('p', note, 'match-heading'));
      const list = element('ul', '', 'matches');
      for (const org of found) {
        const li = element('li');
        li.append(button(org.name, () => single(org)), element('span', org.type.replaceAll('_', ' ')));
        list.append(li);
      }
      results.append(list);
    } else {
      const assessed = found.filter(o => o.policies.has(key));
      const required = assessed.filter(o => o.policies.get(key).cell.dataset.disclosure === 'required');
      const population = scope.selectedOptions[0].textContent;
      note = population + ' · ' + assessed.length + ' of ' + found.length + ' assessed' +
        (q ? ' for this search' : '') + '.';
      if (assessed.length) note += ' Disclosure required in ' + required.length + ' of ' +
        assessed.length + ' assessed records. Exceptions vary.';
      const conflicts = assessed.filter(o => o.policies.get(key).cell.dataset.conflict);
      if (conflicts.length) note += ' Conflicting sources for ' + conflicts.map(o => o.name).join(', ') + '.';
      results.append(element('h2', names.get(key)), element('p', note, 'match-heading'));
      if (!group || scope.value === 'combined') {
        results.append(element('p', 'Journal and publisher records can overlap. These counts describe the selected records only.', 'scope-note'));
      }
      for (const org of assessed) row(org, key, false, false);
      const missing = found.filter(o => !o.policies.has(key));
      if (missing.length) {
        const details = element('details', '', 'missing');
        details.append(element('summary', 'Not assessed here (' + missing.length + ')'));
        for (const org of missing) details.append(link(org.name, '#' + org.id));
        results.append(details);
      }
    }
    timer = setTimeout(() => { count.textContent = note; }, 250);
  }
  function change(push) {
    const url = new URL(location.href);
    const one = orgs.find(o => o.name === field.value);
    for (const [k,v] of [['axis',axis.value], ['org',one ? one.id : ''],
                         ['q',one ? '' : field.value.trim()], ['group',scope.value]]) {
      if (v) url.searchParams.set(k, v);
      else url.searchParams.delete(k);
    }
    url.hash = '';
    if (url.href !== location.href) {
      try { history[push ? 'pushState' : 'replaceState'](null, '', url.href); }
      catch (_) { /* A local-file preview may forbid rewriting its URL. */ }
    }
    render();
  }
  function restore() {
    const query = new URLSearchParams(location.search);
    const org = orgs.find(o => o.id === query.get('org'));
    field.value = org ? org.name : query.get('q') || '';
    scope.value = Object.hasOwn(groups, query.get('group')) ? query.get('group') : '';
    axis.value = names.has(query.get('axis')) ? query.get('axis') : '';
    render();
  }
  field.addEventListener('input', e => { if (!e.isComposing) change(false); });
  field.addEventListener('compositionend', () => change(false));
  [scope, axis].forEach(el => el.addEventListener('change', () => change(true)));
  form.querySelectorAll('[data-task]').forEach(el => el.addEventListener('click', () => {
    axis.value = el.dataset.task; change(true); axis.focus();
  }));
  form.addEventListener('submit', e => { e.preventDefault(); change(true); });
  form.addEventListener('reset', e => {
    e.preventDefault();
    field.value = axis.value = scope.value = '';
    change(true); field.focus();
  });
  window.addEventListener('popstate', restore);
  form.hidden = false;
  restore();
})();
