(() => {
  const scroller = document.getElementById('scroller');
  if (!scroller) return;
  const L = document.getElementById('btn-left');
  const R = document.getElementById('btn-right');
  const step = 332;
  const left = () => scroller.scrollBy({left:-step,behavior:'smooth'});
  const right = () => scroller.scrollBy({left: step,behavior:'smooth'});
  L && L.addEventListener('click', left);
  R && R.addEventListener('click', right);
})();
