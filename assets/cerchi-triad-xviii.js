(() => {
  const panel = document.querySelector('.cerchi-triad-xviii [data-module]');
  if (!panel) return;

  const table = panel.nextElementSibling;
  const rows = [...table.querySelectorAll('tbody tr')];
  const headers = [...table.querySelectorAll('thead th')];
  const form = panel.querySelector('form');
  const status = panel.querySelector('[role="status"]');
  const comparison = panel.querySelector('.xviii-result');
  const guide = panel.dataset.module;
  const english = document.documentElement.lang === 'en';
  const label = (it, en) => english ? en : it;
  const checked = name => [...form.querySelectorAll(`input[name="${name}"]:checked`)].map(input => input.value);

  function comparisonCard(row) {
    const card = document.createElement('div');
    card.className = 'xviii-card';
    card.dataset.record = row.dataset.record;
    const details = document.createElement('dl');
    [...row.cells].forEach((cell, index) => {
      const term = document.createElement('dt');
      term.append(...[...headers[index].childNodes].map(node => node.cloneNode(true)));
      const description = document.createElement('dd');
      description.append(...[...cell.childNodes].map(node => node.cloneNode(true)));
      details.append(term, description);
    });
    if (row.hidden) {
      const note = document.createElement('p');
      note.textContent = label('Passo selezionato fuori dal filtro', 'Selected passage outside the filter');
      card.append(note);
    }
    card.append(details);
    return card;
  }

  function render(changed) {
    const messages = [];
    let visible;
    if (guide === '52') {
      const area = form.elements.area.value;
      let selected = checked('passage');
      if (selected.length > 2 && changed) {
        changed.checked = false;
        selected = checked('passage');
        messages.push(label('È possibile confrontare al massimo due passi.', 'You can compare up to two passages.'));
      }
      visible = rows.filter(row => area === 'all' || row.dataset.area === area);
      rows.forEach(row => { row.hidden = !visible.includes(row); });
      comparison.replaceChildren(...selected.map(key => rows.find(row => row.dataset.record === `RB-${key}`))
        .filter(() => selected.length === 2).map(comparisonCard));
      comparison.hidden = selected.length !== 2;
      if (selected.length) messages.push(label(`Passi selezionati: ${selected.length}.`, `Selected passages: ${selected.length}.`));
    } else if (guide === '53') {
      const selected = checked('theme');
      visible = rows.filter(row => selected.includes(row.dataset.record));
    } else {
      const filters = ['places', 'dimension', 'testimony'].map(key => [key, checked(key)]);
      visible = rows.filter(row => filters.every(([key, values]) =>
        values.length === 0 || values.some(value => row.dataset[key].split(' ').includes(value))));
    }
    rows.forEach(row => { row.hidden = !visible.includes(row); });
    if (visible.length === 0) messages.push(label('Nessuna riga corrisponde. Ripristina la vista per mostrare tutte le righe.',
      'No matching rows. Reset the view to show all rows.'));
    messages.unshift(label(`Righe visibili: ${visible.length} su ${rows.length}.`,
      `Visible rows: ${visible.length} of ${rows.length}.`));
    status.textContent = messages.join(' ');
  }

  function update(changed) {
    try {
      render(changed);
    } catch (error) {
      rows.forEach(row => { row.hidden = false; });
      form.hidden = status.hidden = comparison.hidden = true;
      throw error;
    }
  }

  form.addEventListener('change', event => update(event.target));
  // R1 XVII: restore derived state after the browser resets the native controls.
  form.addEventListener('reset', () => setTimeout(() => update(), 0));
  update();
  form.hidden = status.hidden = false;
})();
