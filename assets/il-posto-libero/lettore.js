(() => {
  const film = document.querySelector('#schermo');
  const titoli = Array.from(document.querySelectorAll('.scelta a'));
  const sequenza = document.querySelector('#sequenza');
  const suono = document.querySelector('#suono');
  const stato = document.querySelector('#stato');
  let indice = 0;
  let insieme = false;
  let richiesta = 0;

  function mostraSuono() {
    suono.textContent = film.muted || !film.volume ? 'Attiva suono' : 'Disattiva suono';
  }

  function avvia(i, tutti) {
    const turno = ++richiesta;
    const link = titoli[i];
    const titolo = link.querySelector('em').textContent;
    insieme = tutti;
    if (i !== indice || film.error) {
      film.pause();
      titoli[indice].removeAttribute('aria-current');
      indice = i;
      link.setAttribute('aria-current', 'true');
      film.setAttribute('aria-label', titolo);
      film.poster = link.dataset.poster;
      const traccia = film.querySelector('track');
      const attiva = traccia.track.mode === 'showing';
      traccia.src = link.href.replace(/\.mp4$/, '.vtt');
      film.src = link.href;
      if (attiva) traccia.track.mode = 'showing';
    } else {
      film.currentTime = 0;
    }
    stato.textContent = (tutti ? 'In sequenza · ' : '') + titolo;
    sequenza.textContent = tutti ? 'Interrompi sequenza' : 'Guarda il trittico · 1:38';
    film.play().catch(() => {
      if (turno === richiesta && !film.error) {
        stato.textContent = 'Premi Riproduci nel lettore per continuare.';
      }
    });
  }

  function ferma(messaggio) {
    richiesta++;
    insieme = false;
    sequenza.textContent = 'Guarda il trittico · 1:38';
    stato.textContent = messaggio;
  }

  titoli.forEach((link, i) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    avvia(i, false);
    film.scrollIntoView({block: 'nearest'});
  }));
  sequenza.addEventListener('click', () => {
    if (insieme) {
      film.pause();
      ferma('Sequenza interrotta.');
    } else {
      avvia(0, true);
      film.scrollIntoView({block: 'nearest'});
    }
  });
  film.addEventListener('ended', () => {
    if (insieme && indice + 1 < titoli.length) avvia(indice + 1, true);
    else ferma('Fine della visione.');
  });
  film.addEventListener('error', () => {
    ferma('Film non disponibile. Riprova o apri la trascrizione.');
  });
  suono.addEventListener('click', () => {
    if (!film.volume) {
      film.volume = 1;
      film.muted = false;
    } else {
      film.muted = !film.muted;
    }
  });
  film.addEventListener('volumechange', mostraSuono);
  mostraSuono();
  document.querySelector('.comandi').hidden = false;
})();
