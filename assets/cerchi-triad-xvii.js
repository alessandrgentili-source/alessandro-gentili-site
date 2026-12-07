(() => {
  const block = document.querySelector('.cerchi-triad-xvii [data-module]');
  if (!block) return;
  const form = block.querySelector('form');
  const result = block.querySelector('.xvii-result');
  const status = block.querySelector('.xvii-status');
  const en = document.documentElement.lang === 'en';
  const field = name => form.elements.namedItem(name);
  const scope = block.closest('.guide-section');
  const matrix = model(scope.querySelector('[data-matrix] table'));

  function model(table) {
    return { headers: [...table.tHead.rows[0].cells],
             rows: [...table.tBodies[0].rows].map(row => [...row.cells]) };
  }
  function clone(host, source) {
    host.append(...[...source.childNodes].map(n => n.cloneNode(true)));
  }
  function card(title, entries) {
    const group = document.createElement('div');
    group.className = 'xvii-card';
    const name = document.createElement('strong');
    clone(name, title);
    const list = document.createElement('dl');
    for (const [label, value] of entries) {
      const term = document.createElement('dt');
      const detail = document.createElement('dd');
      clone(term, label);
      clone(detail, value);
      list.append(term, detail);
    }
    group.append(name, list);
    return group;
  }
  function rowCard(grid, index) {
    const row = grid.rows[index];
    return card(row[0], row.slice(1).map((cell, i) => [grid.headers[i + 1], cell]));
  }
  function show(cards, message) {
    result.replaceChildren(...cards);
    result.hidden = !cards.length;
    status.textContent = message;
  }
  function reverse() {
    const first = field('first');
    const second = field('second');
    [first.value, second.value] = [second.value, first.value];
  }
  function pairChange(event) {
    if (field('first').value !== field('second').value) return;
    const other = field(event.target.name === 'first' ? 'second' : 'first');
    other.value = [...other.options].find(option => option.value !== event.target.value).value;
  }
  function setupCompare(render, reset) {
    for (const name of ['first', 'second']) field(name).addEventListener('change', pairChange);
    form.querySelector('[data-compare]').addEventListener('click', render);
    form.querySelector('[data-reverse]').addEventListener('click', () => { reverse(); render(); });
    form.addEventListener('reset', () => queueMicrotask(reset));
  }

  status.hidden = false;
  form.hidden = false;
  if (block.dataset.module === '49') {
    const groups = { metal:[2,3,7], tissue:[0,3,4], indicator:[0,5], pairs:[6,7] };
    const filtered = () => {
      const group = groups[field('filter').value];
      show(group ? group.map(index => rowCard(matrix, index)) : [],
           group ? (en ? 'Selected experiments' : 'Prove selezionate') : (en ? 'All experiments' : 'Tutte le prove'));
    };
    field('filter').addEventListener('change', filtered);
    setupCompare(() => {
      const selected = ['first','second'].map(n => Number(field(n).value) - 1);
      const label = selected.map(i => matrix.rows[i][0].textContent.split(' · ')[0]).join(' / ');
      show(selected.map(index => rowCard(matrix,index)), (en ? 'Comparison: ' : 'Confronto: ') + label);
    }, filtered);
    filtered();
  } else if (block.dataset.module === '50') {
    const render = () => {
      const index = Number(field('perspective').value);
      show([rowCard(matrix,index)], matrix.rows[index][0].textContent);
    };
    form.addEventListener('change', render);
    render();
  } else {
    const scenarios = model(scope.querySelector('[data-scenarios] table'));
    const render = () => {
      const selected = ['first','second'].map(n => Number(field(n).value));
      const scenario = Number(field('scenario').value);
      show([...selected.map(i => card(matrix.headers[i], matrix.rows.map(row => [row[0],row[i]]))),
            rowCard(scenarios,scenario)],
           selected.map(i => matrix.headers[i].textContent).join(' / ') + '. ' + scenarios.rows[scenario][0].textContent);
    };
    field('scenario').addEventListener('change', render);
    setupCompare(render, render);
    render();
  }
})();
