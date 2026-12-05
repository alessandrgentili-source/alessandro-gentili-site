(() => {
  const block = document.querySelector('.cerchi-triad-xvi [data-module]');
  if (!block) return;
  const form = block.querySelector('form');
  const matrix = block.querySelector('[data-matrix]');
  const result = block.querySelector('.xvi-result');
  const select = name => form.elements.namedItem(name);
  const control = name => form.querySelector(`[data-${name}]`);

  function show(content) {
    result.replaceChildren(...content);
    result.hidden = !content.length;
    matrix.toggleAttribute('data-filtered', Boolean(content.length));
  }

  function tableModel(table) {
    return { headers: [...table.tHead.rows[0].cells],
             rows: [...table.tBodies[0].rows].map(row => [...row.cells]) };
  }

  function card(model, row, columns) {
    const group = document.createElement('div');
    group.className = 'xvi-card';
    const title = document.createElement('strong');
    title.append(...[...model.rows[row][0].childNodes].map(n => n.cloneNode(true)));
    const fields = document.createElement('dl');
    for (const column of columns) {
      const term = document.createElement('dt');
      const detail = document.createElement('dd');
      term.append(...[...model.headers[column].childNodes].map(n => n.cloneNode(true)));
      detail.append(...[...model.rows[row][column].childNodes].map(n => n.cloneNode(true)));
      fields.append(term, detail);
    }
    group.append(title, fields);
    return group;
  }

  if (block.dataset.module === '46') {
    const places = tableModel(matrix.querySelector('[data-places] table'));
    const cases = tableModel(matrix.querySelector('[data-cases] table'));
    const routes = [...matrix.querySelector('[data-routes]').children];
    // From the painted walls and workshops to education, offices and correction.
    // The seventh enclosure is a documented gap and has no inferred connection.
    const connections = [[2], [1], [1], [1], [1], [1], [1, 2, 3], [], [1]];
    const place = select('place');
    const route = select('route');
    const situation = select('case');
    const routePanel = n => {
      const panel = document.createElement('dl');
      panel.className = 'xvi-card';
      panel.append(routes[(n - 1) * 2].cloneNode(true), routes[(n - 1) * 2 + 1].cloneNode(true));
      return panel;
    };

    function render() {
      const p = Number(place.value);
      const r = Number(route.value);
      const c = Number(situation.value);
      if (!p && !r && !c) return show([]);
      const chosenPlaces = p ? [p - 1] : connections.flatMap((rel, i) => rel.includes(r) ? [i] : []);
      const chosenRoutes = r ? [r] : p ? connections[p - 1] : [];
      const comparisons = chosenRoutes.includes(3)
        ? (c ? [c - 1] : cases.rows.map((_, i) => i))
        : [];
      show([...chosenPlaces.map(i => card(places, i, [1, 2])),
            ...chosenRoutes.map(routePanel), ...comparisons.map(i => card(cases, i, [1, 2]))]);
    }

    place.addEventListener('change', () => { route.value = '0'; situation.value = '0'; render(); });
    route.addEventListener('change', () => { place.value = '0'; situation.value = '0'; render(); });
    situation.addEventListener('change', () => {
      if (situation.value !== '0') { place.value = '0'; route.value = '3'; }
      render();
    });
    control('reset').addEventListener('click', () => { form.reset(); render(); });
  } else {
    const model = tableModel(matrix.querySelector('table'));
    const first = select('first');
    const second = select('second');
    const lens = select('lens');
    const marinetti = block.dataset.module === '47';

    function sync() {
      for (const option of second.options) option.disabled = option.value === first.value;
      if (second.value === first.value) second.value = String((Number(first.value) + 1) % model.rows.length);
      control('reverse').disabled = Number(second.value) >= model.rows.length;
    }
    function compare() {
      sync();
      const dim = Number(lens.value) + 1;
      const columns = !marinetti && dim !== 1 ? [1, dim] : [dim];
      const selected = [Number(first.value), Number(second.value)].filter(i => i < model.rows.length);
      show(selected.map(i => card(model, i, columns)));
    }

    first.addEventListener('change', compare);
    second.addEventListener('change', compare);
    lens.addEventListener('change', compare);
    control('compare').addEventListener('click', compare);
    control('reverse').addEventListener('click', () => {
      const previous = first.value;
      const next = second.value;
      first.value = next;
      sync();
      second.value = previous;
      compare();
    });
    control('reset').addEventListener('click', () => { form.reset(); sync(); show([]); });
    if (marinetti) {
      control('preset').addEventListener('click', () => {
        first.value = '1';
        sync();
        second.value = '0';
        lens.value = '4';
        compare();
      });
      compare();
    } else {
      sync();
    }
  }

  form.addEventListener('submit', event => event.preventDefault());
  form.hidden = false;
})();
