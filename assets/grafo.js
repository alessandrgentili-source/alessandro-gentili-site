/* Adattamento del motore di Nodi (baseline 9583950d96d). I dati sono nell’indice HTML. */
(() => {
  const ui = document.querySelector('#graph');
  if (!ui || !window.ResizeObserver || !window.IntersectionObserver) return;

  const svg = ui.querySelector('svg');
  const world = svg.querySelector('.map-world');
  const detail = ui.querySelector('#map-detail');
  const initialDetail = [...detail.children].map(child => child.cloneNode(true));
  const status = ui.querySelector('#map-status');
  const nodeSelect = ui.querySelector('#pick-node');
  const edgeSelect = ui.querySelector('#pick-edge');
  const pauseButton = ui.querySelector('[data-action="pause"]');
  const viewButtons = [...ui.querySelectorAll('[data-view]')];
  const directory = document.querySelector('#directory');
  const relations = document.querySelector('#relations');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');

  const allNodes = new Map([...directory.querySelectorAll('[data-node]')].map(item => {
    const title = item.querySelector('h4').textContent;
    return [item.dataset.node, {id: item.dataset.node, title, item}];
  }));
  const allEdges = [...relations.querySelectorAll('[data-from]')].map(item => ({
    id: item.id, from: item.dataset.from, to: item.dataset.to,
    title: item.querySelector('h4').textContent, state: item.dataset.state, item
  }));
  const edgeById = new Map(allEdges.map(edge => [edge.id, edge]));
  const views = {
    panoramica: ['AG','AR','LU','SC','LP','CO','SI','OP'],
    cultura: ['SC','CE','TE','SA','GU','TR','PO','NO','RA'],
    strategia: ['IN','LP','PS','ME','SY'],
    trasversali: ['AG','AR','LU','CO','CT','LE','SI','OP']
  };
  const wide = {
    panoramica: [[.25,.18],[.75,.18],[.5,.42],[.16,.51],[.84,.51],[.25,.78],[.50,.78],[.75,.78]],
    cultura: [[.18,.16],[.5,.40],[.8,.19],[.78,.47],[.24,.42],[.47,.14],[.14,.76],[.50,.73],[.79,.75]],
    strategia: [[.21,.24],[.50,.24],[.26,.66],[.50,.66],[.74,.66]],
    trasversali: [[.19,.21],[.41,.19],[.33,.48],[.14,.72],[.43,.75],[.72,.73],[.70,.23],[.83,.47]],
    nesso: [[.29,.47],[.71,.47]]
  };
  const narrow = {
    panoramica: [[.24,.12],[.75,.12],[.5,.33],[.25,.53],[.75,.53],[.25,.72],[.75,.72],[.5,.89]],
    cultura: [[.24,.12],[.63,.28],[.76,.12],[.76,.50],[.25,.46],[.25,.65],[.25,.85],[.73,.70],[.75,.87]],
    strategia: [[.25,.19],[.72,.34],[.26,.52],[.72,.68],[.26,.83]],
    trasversali: [[.23,.10],[.76,.10],[.5,.28],[.26,.47],[.26,.66],[.73,.67],[.73,.46],[.51,.88]],
    nesso: [[.38,.31],[.62,.68]]
  };
  const shapes = {
    RA: 'map-method', CO: 'map-invite', SI: 'map-future', OP: 'map-future', LU: 'map-nucleus'
  };
  const typePaths = {
    'map-method': 'M0 -7 7 0 0 7 -7 0Z',
    'map-invite': 'M5 -5A7 7 0 1 0 6 4',
    'map-future': 'M-6 -6H6V6H-6Z'
  };
  let nodes = [], edges = [], view = 'panoramica';
  let selectedNode = null, gesture = null;
  let width = 0, height = 0, scale = 1, offsetX = 0, offsetY = 0;
  let paused = motion.matches, visible = false, frame = 0, remaining = 0, lastStep = 0;

  function svgElement(tag, attributes, parent) {
    const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    parent.append(element);
    return element;
  }

  function draw() {
    for (const {a, b, line, hit} of edges) {
      for (const segment of [line, hit]) {
        segment.setAttribute('x1', a.x);
        segment.setAttribute('y1', a.y);
        segment.setAttribute('x2', b.x);
        segment.setAttribute('y2', b.y);
      }
    }
    for (const node of nodes) node.group.setAttribute('transform', `translate(${node.x},${node.y})`);
  }

  function constrain(node) {
    const margin = Math.min(width / 2, node.labelWidth / 2 + 9);
    node.x = Math.max(margin, Math.min(width - margin, node.x));
    node.y = Math.max(23, Math.min(height - 30, node.y));
  }

  function arrange() {
    const bounds = svg.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    width = bounds.width;
    height = bounds.height;
    const positions = (width < 700 ? narrow : wide)[view];
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
    for (const [index, node] of nodes.entries()) {
      const [x, y] = positions[index];
      node.labelWidth = node.label.getComputedTextLength();
      node.x = width * x;
      node.y = height * y;
      node.vx = node.vy = 0;
      constrain(node);
      node.homeX = node.x;
      node.homeY = node.y;
    }
    for (const edge of edges) edge.rest = Math.hypot(edge.a.x - edge.b.x, edge.a.y - edge.b.y) * .97;
    syncViewport();
    draw();
    wake(120);
  }

  function renderView(nextView, edge = null) {
    view = nextView;
    const ids = edge ? [edge.from, edge.to] : views[view];
    world.replaceChildren();
    const network = svgElement('g', {class: 'map-network'}, world);
    const points = svgElement('g', {class: 'map-points'}, world);
    nodes = ids.map(id => {
      const node = allNodes.get(id);
      const kind = shapes[id] || 'map-public';
      const group = svgElement('g', {
        class: `map-node ${kind}`, 'data-point': id, role: 'button',
        tabindex: '0', 'aria-label': `${node.title}, ${node.item.querySelector('.stato').textContent}`
      }, points);
      svgElement('circle', {class: 'node-hit', r: 23}, group);
      svgElement('circle', {class: 'node-halo', r: id === 'LU' ? 14 : 12}, group);
      if (typePaths[kind]) svgElement('path', {class: 'node-shape', d: typePaths[kind]}, group);
      else svgElement('circle', {class: 'node-shape', r: id === 'LU' ? 7 : 4.5}, group);
      const label = svgElement('text', {y: id === 'LU' ? 37 : 30, 'text-anchor': 'middle'}, group);
      label.textContent = node.title;
      return {...node, group, label};
    });
    const pointById = new Map(nodes.map(node => [node.id, node]));
    edges = allEdges.filter(item => edge ? item === edge : ids.includes(item.from) && ids.includes(item.to))
      .map(item => {
        const group = svgElement('g', {
          class: `map-edge${item.state === 'Prospettico' ? ' speculative' : ''}`,
          'data-edge': item.id
        }, network);
        const line = svgElement('line', {class: 'edge-line'}, group);
        const hit = svgElement('line', {class: 'edge-hit'}, group);
        return {...item, group, line, hit, a: pointById.get(item.from), b: pointById.get(item.to)};
      });
    viewButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === view)));
    scale = 1;
    offsetX = offsetY = 0;
    arrange();
    select();
  }

  function relatedEdges(id) {
    return allEdges.filter(edge => edge.from === id || edge.to === id);
  }

  function select(node = null, edge = null) {
    selectedNode = node;
    nodeSelect.replaceChildren(new Option('Scegli un progetto', ''), ...nodes.map(item => new Option(item.title, item.id)));
    const choices = node ? relatedEdges(node.id) : edges;
    edgeSelect.replaceChildren(new Option('Scegli una relazione', ''), ...choices.map(item => new Option(item.title, item.id)));
    nodeSelect.value = node?.id ?? '';
    edgeSelect.value = edge?.id ?? '';
    for (const item of nodes) {
      const active = item.id === node?.id || item.id === edge?.from || item.id === edge?.to;
      item.group.classList.toggle('active', active);
      item.group.setAttribute('aria-pressed', String(active));
    }
    for (const item of edges) item.group.classList.toggle('active', edge ? item.id === edge.id : item.from === node?.id || item.to === node?.id);
    svg.classList.toggle('has-selection', Boolean(node || edge));

    if (edge) {
      const [, state, reason, limit] = edge.item.children;
      const heading = document.createElement('h3');
      heading.textContent = edge.title;
      const links = document.createElement('div');
      links.className = 'detail-links';
      for (const id of [edge.from, edge.to]) {
        const button = document.createElement('button');
        button.type = 'button';
        button.dataset.chooseNode = id;
        button.textContent = allNodes.get(id).title;
        links.append(button);
      }
      detail.replaceChildren(state.cloneNode(true), heading, reason.cloneNode(true), limit.cloneNode(true), links);
    } else if (node) {
      const [, state, functionText, result, access] = node.item.children;
      const heading = document.createElement('h3');
      heading.textContent = node.title;
      const list = document.createElement('ul');
      list.className = 'detail-links';
      for (const item of choices) {
        const li = document.createElement('li');
        const button = document.createElement('button');
        button.type = 'button';
        button.dataset.chooseEdge = item.id;
        button.textContent = item.title;
        li.append(button);
        list.append(li);
      }
      detail.replaceChildren(state.cloneNode(true), heading, functionText.cloneNode(true), result.cloneNode(true), access.cloneNode(true), list);
      const field = {SC: 'cultura', LP: 'strategia'}[node.id];
      if (view === 'panoramica' && field) {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'field-action';
        button.dataset.openView = field;
        button.textContent = 'Esplora il campo →';
        detail.insertBefore(button, list);
      }
    } else {
      detail.replaceChildren(...initialDetail.map(child => child.cloneNode(true)));
    }
    status.textContent = edge ? `Nesso selezionato: ${edge.title}` : node ? `Nodo selezionato: ${node.title}` : 'Selezione azzerata.';
  }

  function openEdge(edge) {
    if (!edges.some(item => item.id === edge.id)) renderView('nesso', edge);
    select(null, edge);
  }

  nodeSelect.addEventListener('change', () => select(allNodes.get(nodeSelect.value)));
  edgeSelect.addEventListener('change', () => {
    const edge = edgeById.get(edgeSelect.value);
    if (edge) openEdge(edge);
    else select(selectedNode);
  });
  for (const button of viewButtons) button.addEventListener('click', () => renderView(button.dataset.view));
  const focusDetail = () => {
    const heading = detail.querySelector('h3');
    heading.tabIndex = -1;
    heading.focus();
  };
  detail.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.dataset.openView) {
      const field = button.dataset.openView;
      renderView(field);
      viewButtons.find(control => control.dataset.view === field).focus();
      return;
    }
    if (button.dataset.chooseEdge) openEdge(edgeById.get(button.dataset.chooseEdge));
    if (button.dataset.chooseNode) select(allNodes.get(button.dataset.chooseNode));
    focusDetail();
  });
  svg.addEventListener('focusin', event => {
    const node = nodes.find(item => item.id === event.target.dataset.point);
    if (!node) return;
    const x = width / 2 + offsetX + scale * (node.x - width / 2);
    const y = height / 2 + offsetY + scale * (node.y - height / 2);
    const margin = Math.min(width / 2, node.labelWidth * scale / 2 + 9);
    offsetX += Math.max(margin, Math.min(width - margin, x)) - x;
    offsetY += Math.max(24, Math.min(height - 36 * scale, y)) - y;
    syncViewport();
  });
  svg.addEventListener('keydown', event => {
    const id = event.target.dataset.point;
    if (id && ['Enter', ' '].includes(event.key)) {
      event.preventDefault();
      select(allNodes.get(id));
    }
    if (event.key === 'Escape') select();
  });

  function syncViewport() {
    const limitX = width * (.18 + (scale - 1) / 2);
    const limitY = height * (.18 + (scale - 1) / 2);
    offsetX = Math.max(-limitX, Math.min(limitX, offsetX));
    offsetY = Math.max(-limitY, Math.min(limitY, offsetY));
    world.setAttribute('transform', `translate(${width / 2 + offsetX},${height / 2 + offsetY}) scale(${scale}) translate(${-width / 2},${-height / 2})`);
  }

  function simulate() {
    const held = gesture?.node;
    for (let i = 0; i < nodes.length; i += 1) {
      const a = nodes[i];
      for (let j = i + 1; j < nodes.length; j += 1) {
        const b = nodes[j];
        const dx = a.x - b.x || .01;
        const dy = a.y - b.y || .01;
        const distance = Math.hypot(dx, dy);
        const repulsion = Math.min(6, 1750 / Math.max(120, distance ** 2));
        let fx = dx * repulsion / distance;
        let fy = dy * repulsion / distance;

        // Collisione tra le aree che comprendono sia il punto sia l’etichetta.
        const overlapX = (a.labelWidth + b.labelWidth) / 2 + 10 - Math.abs(dx);
        const overlapY = 42 - Math.abs(dy);
        if (overlapX > 0 && overlapY > 0) {
          if (overlapX < overlapY) fx += Math.sign(dx) * overlapX * .12;
          else fy += Math.sign(dy) * overlapY * .12;
        }
        a.vx += fx;
        a.vy += fy;
        b.vx -= fx;
        b.vy -= fy;
      }
    }
    for (const {a, b, rest} of edges) {
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const distance = Math.hypot(dx, dy) || 1;
      const spring = (distance - rest) * .019 / distance;
      a.vx += dx * spring;
      a.vy += dy * spring;
      b.vx -= dx * spring;
      b.vy -= dy * spring;
    }
    let speed = 0;
    for (const n of nodes) {
      if (n === held) {
        n.vx = n.vy = 0;
        continue;
      }
      n.vx = (n.vx + (n.homeX - n.x) * .045) * .78;
      n.vy = (n.vy + (n.homeY - n.y) * .045) * .78;
      n.x += n.vx;
      n.y += n.vy;
      constrain(n);
      speed = Math.max(speed, Math.hypot(n.vx, n.vy));
    }
    return speed;
  }

  function canRun() {
    return visible && !paused && !document.hidden;
  }

  function schedule() {
    if (!frame && remaining > 0 && canRun()) frame = requestAnimationFrame(tick);
  }

  function tick(time) {
    frame = 0;
    if (!canRun()) return;
    if (time - lastStep >= 15) {
      lastStep = time;
      const speed = simulate();
      draw();
      remaining = speed < .045 ? 0 : remaining - 1;
    }
    schedule();
  }

  function wake(steps) {
    remaining = Math.max(remaining, steps);
    schedule();
  }

  function stop() {
    cancelAnimationFrame(frame);
    frame = 0;
  }

  function setPaused(value) {
    paused = value;
    pauseButton.textContent = paused ? 'Riprendi' : 'Pausa';
    pauseButton.setAttribute('aria-label', paused ? 'Riprendi il movimento' : 'Metti in pausa il movimento');
    if (paused) stop();
    else wake(90);
  }

  ui.querySelector('.map-tools').addEventListener('click', event => {
    const action = event.target.closest('button')?.dataset.action;
    if (action === 'pause') setPaused(!paused);
    if (action === 'reset') {
      renderView('panoramica');
      status.textContent = 'Panoramica ripristinata.';
    }
    if (action === 'plus' || action === 'minus') {
      const prior = scale;
      scale = Math.max(.7, Math.min(2.5, scale * (action === 'plus' ? 1.25 : .8)));
      offsetX *= scale / prior;
      offsetY *= scale / prior;
      syncViewport();
      status.textContent = `Scala della mappa: ${Math.round(scale * 100)}%.`;
    }
  });

  svg.addEventListener('pointerdown', event => {
    if (gesture || !event.isPrimary || event.button !== 0) return;
    const point = event.target.closest('[data-point]');
    const edge = event.target.closest('[data-edge]');
    if (edge && !point) {
      openEdge(edgeById.get(edge.dataset.edge));
      return;
    }
    if (!point && event.pointerType !== 'mouse') return;
    const node = point ? nodes.find(item => item.id === point.dataset.point) : null;
    if (node) select(node);
    gesture = {id: event.pointerId, node, x: event.clientX, y: event.clientY};
    svg.setPointerCapture(event.pointerId);
    svg.classList.add('is-dragging');
  });
  svg.addEventListener('pointermove', event => {
    if (event.pointerId !== gesture?.id) return;
    const dx = event.clientX - gesture.x;
    const dy = event.clientY - gesture.y;
    gesture.x = event.clientX;
    gesture.y = event.clientY;
    if (gesture.node) {
      gesture.node.x += dx / scale;
      gesture.node.y += dy / scale;
      constrain(gesture.node);
      draw();
      wake(105);
    } else {
      offsetX += dx;
      offsetY += dy;
      syncViewport();
    }
  });
  function finish(event) {
    if (event.pointerId !== gesture?.id) return;
    gesture = null;
    svg.classList.remove('is-dragging');
    wake(105);
  }
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) svg.addEventListener(event, finish);
  motion.addEventListener('change', event => setPaused(event.matches));
  document.addEventListener('visibilitychange', () => canRun() ? schedule() : stop());
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (canRun()) schedule();
    else stop();
  }).observe(svg);

  for (const link of relations.querySelectorAll('a[href^="#voce-"]')) {
    link.addEventListener('click', () => { directory.open = true; });
  }
  let printStates;
  addEventListener('beforeprint', () => {
    printStates = [directory.open, relations.open];
    directory.open = relations.open = true;
  });
  addEventListener('afterprint', () => {
    if (printStates) [directory.open, relations.open] = printStates;
  });

  ui.hidden = false;
  renderView('panoramica');
  setPaused(paused);
  new ResizeObserver(arrange).observe(svg);
  directory.open = relations.open = false;
})();
