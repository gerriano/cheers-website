/**
 * Motion system: Lenis smooth scroll + GSAP ScrollTrigger.
 *
 * Rules (performance + accessibility):
 * - Nothing loads unless the page has motion targets and motion is allowed
 *   (html.motion-ok, set by the inline head script).
 * - Lenis only on fine pointers (desktop); touch devices keep native scroll.
 * - Reveals are short (<= 0.7s), small offsets, transform/opacity only.
 * - If anything fails, reveal targets are made visible immediately.
 */
const root = document.documentElement;

function showEverything() {
  root.classList.remove('motion-ok');
}

async function start() {
  if (!root.classList.contains('motion-ok')) return;
  const reveals = document.querySelectorAll<HTMLElement>('[data-reveal]');
  const parallax = document.querySelectorAll<HTMLElement>('[data-parallax]');
  if (!reveals.length && !parallax.length) return showEverything();

  const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
  gsap.registerPlugin(ScrollTrigger);
  root.classList.add('motion-started');

  if (window.matchMedia('(pointer: fine)').matches) {
    const { default: Lenis } = await import('lenis');
    const lenis = new Lenis({ lerp: 0.12, wheelMultiplier: 1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  // Group reveals that share a parent so siblings stagger naturally.
  const groups = new Map<Element, HTMLElement[]>();
  reveals.forEach((el) => {
    const key = el.closest('[data-reveal-group]') ?? el;
    groups.set(key, [...(groups.get(key) ?? []), el]);
  });
  groups.forEach((els, trigger) => {
    gsap.to(els, {
      opacity: 1,
      y: 0,
      duration: 0.7,
      ease: 'expo.out',
      stagger: 0.06,
      scrollTrigger: { trigger, start: 'top 88%', once: true },
    });
  });

  // Decorative layers only — never text or controls.
  parallax.forEach((el) => {
    const amount = Number(el.dataset.parallax) || 10;
    gsap.to(el, { yPercent: amount, ease: 'none', scrollTrigger: { trigger: el.parentElement ?? el, scrub: true } });
  });

  // Fonts and images change layout after load; recompute trigger positions.
  document.fonts?.ready.then(() => ScrollTrigger.refresh());
  window.addEventListener('load', () => ScrollTrigger.refresh(), { once: true });
}

start().catch(showEverything);
// Safety net: if motion has not started within 3s (slow network, blocked script), show content.
setTimeout(() => {
  if (root.classList.contains('motion-ok') && !root.classList.contains('motion-started')) showEverything();
}, 3000);
