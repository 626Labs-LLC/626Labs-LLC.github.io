// Tap anyone in the scene and they hop.
document.querySelectorAll('.scene .pal').forEach(function (p) {
  p.addEventListener('click', function () {
    p.classList.remove('hop'); void p.getBoundingClientRect(); p.classList.add('hop');
  });
  p.addEventListener('animationend', function (e) { if (e.animationName === 'hop') p.classList.remove('hop'); });
});
