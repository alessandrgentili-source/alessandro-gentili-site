const coverDialog = document.getElementById('copertina-dialog');
const coverTrigger = document.querySelector('.cc-cover-open');
const coverImage = document.querySelector('.cc-fascicolo figure img');

coverTrigger.addEventListener('click', () => {
  if (!coverDialog.querySelector('img')) {
    coverDialog.append(coverImage.cloneNode());
  }
  coverDialog.showModal();
});
