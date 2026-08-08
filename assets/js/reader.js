function initScrollReveal() {
  const panels = document.querySelectorAll('.panel');
  if (!panels.length) return;
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.2 });
  panels.forEach((panel) => observer.observe(panel));
}

function initProgressBar() {
  const fill = document.querySelector('.progress-fill');
  if (!fill) return;
  const update = () => {
    const scrollable = document.documentElement.scrollHeight - window.innerHeight;
    const progress = scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0;
    fill.style.width = progress + '%';
  };
  window.addEventListener('scroll', update, { passive: true });
  update();
}

document.addEventListener('DOMContentLoaded', () => {
  initScrollReveal();
  initProgressBar();
});
