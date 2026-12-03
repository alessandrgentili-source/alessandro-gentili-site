(() => {
  const section = document.querySelector('.cerchi-triad-xv .guide-section:has([data-xv-mode="43"], [data-xv-mode="44"], [data-xv-mode="45"])');
  if (!section) return;

  const form = section.querySelector('[data-xv-mode]');
  const select = form.querySelector('[data-xv-pick]');
  const status = form.querySelector('[data-xv-status]');
  const jump = form.querySelector('[data-xv-jump]');
  const language = document.documentElement.lang;
  const rows = table => [...section.querySelectorAll(`[data-xv-table="${table}"] tbody tr`)];
  const label = row => row.cells[0].textContent.trim();
  const key = value => value.trim().toLocaleLowerCase(language);
  const markRows = (all, active) => {
    all.forEach(row => row.toggleAttribute('data-xv-current', active.includes(row)));
  };

  function showJump(row) {
    jump.hidden = !row;
    if (row) jump.hash = row.id;
  }

  function showControls() {
    form.hidden = false;
    form.closest('.xv-explorer').hidden = false;
  }

  function enableBerger() {
    const matrix = section.querySelector('[data-xv-table="berger"]');
    const lenses = rows('berger');
    const panel = form.querySelector('[data-xv-panel]');
    const captions = section.querySelector('[data-xv-captions]');

    function render() {
      const selected = Number(select.value);
      const row = lenses[selected];
      status.value = label(row);
      markRows(lenses, [row]);
      panel.replaceChildren(...[...row.cells].slice(1).flatMap((cell, index) => {
        const term = document.createElement('dt');
        term.textContent = matrix.tHead.rows[0].cells[index + 1].textContent;
        const description = document.createElement('dd');
        description.append(...[...cell.childNodes].map(node => node.cloneNode(true)));
        return [term, description];
      }));
      captions.dataset.xvSelected = String(selected === 3);
      if (selected === 3) captions.open = true;
    }

    select.addEventListener('change', render);
    render();
  }

  function enableFenton() {
    const dimensions = rows('fenton');

    function render() {
      const row = select.value === '' ? undefined : dimensions[Number(select.value)];
      markRows(dimensions, row ? [row] : []);
      status.value = row ? `${label(row)} · ${row.dataset.xvEvidence}` : '';
      showJump(row);
    }

    select.addEventListener('change', render);
    form.addEventListener('reset', () => requestAnimationFrame(render));
    render();
  }

  if (form.dataset.xvMode === '44') {
    enableBerger();
    showControls();
    return;
  }

  if (form.dataset.xvMode === '45') {
    enableFenton();
    showControls();
    return;
  }

  const matrix = section.querySelector('[data-xv-table="threshold"]');
  const thresholds = rows('threshold');
  const scenes = rows('scene');
  const choices = [...form.querySelectorAll('[name="threshold"]')];
  const rationale = form.querySelector('[data-xv-rationale]');
  const links = form.querySelector('[data-xv-related]');
  const connections = scenes.map(scene => scene.cells[1].textContent.split(',').map(key));

  function render() {
    const scene = select.value === '' ? undefined : scenes[Number(select.value)];
    const active = thresholds.filter((_, index) => choices[index].checked);
    markRows(thresholds, active);
    matrix.toggleAttribute("data-xv-compare", active.length > 1);
    markRows(scenes, scene ? [scene] : []);
    status.value = active.map(label).join(' · ');
    rationale.hidden = !scene;
    rationale.textContent = scene ? scene.cells[2].textContent : '';
    links.replaceChildren(...active.map(row => {
      const link = document.createElement('a');
      link.href = '#' + row.id;
      link.textContent = label(row);
      return link;
    }));
    showJump(scene);
  }

  select.addEventListener('change', () => {
    const scene = select.value === '' ? [] : connections[Number(select.value)];
    choices.forEach((choice, index) => { choice.checked = scene.includes(key(label(thresholds[index]))); });
    render();
  });
  choices.forEach(choice => choice.addEventListener('change', () => {
    select.value = '';
    render();
  }));
  form.addEventListener('reset', () => requestAnimationFrame(render));
  render();
  showControls();
})();
