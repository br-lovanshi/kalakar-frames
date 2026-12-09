import Lenis from "lenis";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

let lenis: Lenis | null = null;
if (!reduce) {
  lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((t) => lenis!.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
}

/* ---------- cursor (built once, survives page swaps) ---------- */
const cursor = document.querySelector<HTMLElement>(".cursor") || document.createElement("div");
const cx = gsap.quickTo(cursor, "x", { duration: 0.35, ease: "power3" });
const cy = gsap.quickTo(cursor, "y", { duration: 0.35, ease: "power3" });
addEventListener("pointermove", (e) => { cx(e.clientX); cy(e.clientY); }, { passive: true });
document.addEventListener("pointerover", (e) => {
  const t = (e.target as HTMLElement).closest<HTMLElement>("[data-cursor]");
  cursor.classList.toggle("big", !!t);
  cursor.textContent = t?.dataset.cursor || "";
});

/* ---------- helpers ---------- */
function splitWords(el: HTMLElement) {
  if (el.dataset.splitDone) return;
  const walk = (node: Node): Node[] => {
    if (node.nodeType === 3) {
      return (node.textContent || "").split(/(\s+)/).filter(Boolean).map((t) => {
        if (/^\s+$/.test(t)) return document.createTextNode(" ");
        const w = document.createElement("span"); w.className = "w";
        const i = document.createElement("span"); i.textContent = t; w.append(i); return w;
      });
    }
    if (node.nodeType === 1 && (node as HTMLElement).tagName === "BR") return [node.cloneNode()];
    const c = node.cloneNode(false) as HTMLElement;
    [...node.childNodes].flatMap(walk).forEach((n) => c.append(n));
    return [c];
  };
  const parts = [...el.childNodes].flatMap(walk);
  el.replaceChildren(...parts);
  el.querySelectorAll<HTMLElement>(".w > span").forEach((s, i) => (s.style.transitionDelay = `${i * 55}ms`));
  el.dataset.splitDone = "1";
}

function initReveal() {
  document.querySelectorAll<HTMLElement>(".split").forEach(splitWords);
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }), { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
  document.querySelectorAll("[data-reveal], .split").forEach((el, i) => {
    const d = (el as HTMLElement).dataset.delay;
    if (d) (el as HTMLElement).style.transitionDelay = d;
    io.observe(el);
  });
}

function initHeader() {
  const h = document.querySelector<HTMLElement>(".site-header");
  if (!h) return;
  let last = 0;
  ScrollTrigger.create({
    start: 0, end: "max",
    onUpdate: (s) => {
      const y = s.scroll();
      h.classList.toggle("is-solid", y > 40);
      h.classList.toggle("is-hidden", y > 300 && y > last && !document.body.classList.contains("menu-open"));
      last = y;
    },
  });
  const btn = document.querySelector<HTMLButtonElement>(".menu-btn");
  btn?.addEventListener("click", () => {
    const open = document.body.classList.toggle("menu-open");
    btn.setAttribute("aria-expanded", String(open));
    open ? lenis?.stop() : lenis?.start();
  });
  document.querySelectorAll(".nav-links a").forEach((a) => a.addEventListener("click", () => { document.body.classList.remove("menu-open"); lenis?.start(); }));
}

/* parallax + rotating lens + horizontal scroll sections */
function initScrollFx() {
  if (reduce) return;
  gsap.utils.toArray<HTMLElement>("[data-speed]").forEach((el) => {
    gsap.to(el, { yPercent: -Number(el.dataset.speed) * 10, ease: "none", scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: true } });
  });
  gsap.utils.toArray<HTMLElement>("[data-spin]").forEach((el) => {
    gsap.to(el, { rotate: Number(el.dataset.spin) || 180, ease: "none", scrollTrigger: { trigger: document.body, start: 0, end: "max", scrub: 1 } });
  });
  gsap.utils.toArray<HTMLElement>("[data-scale-in]").forEach((el) => {
    gsap.fromTo(el, { scale: 0.86, borderRadius: "48px" }, { scale: 1, borderRadius: "22px", ease: "none", scrollTrigger: { trigger: el, start: "top bottom", end: "top 30%", scrub: true } });
  });
  const h = document.querySelector<HTMLElement>("[data-hscroll]");
  if (h && matchMedia("(min-width: 900px)").matches) {
    const track = h.querySelector<HTMLElement>("[data-hscroll-track]")!;
    gsap.to(track, {
      x: () => -(track.scrollWidth - innerWidth + 40), ease: "none",
      scrollTrigger: { trigger: h, start: "top top", end: () => `+=${track.scrollWidth - innerWidth}`, scrub: 1, pin: true, invalidateOnRefresh: true },
    });
  }
}

/* clips: 4-5 s silent loops, play only while on screen */
function initClips() {
  const clips = document.querySelectorAll<HTMLElement>(".clip");
  if (clips.length) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target.querySelector<HTMLVideoElement>("video[data-src]");
      if (!v) return;
      if (e.isIntersecting) {
        if (!v.getAttribute("src")) v.src = v.dataset.src || "";
        v.play().then(() => e.target.classList.add("is-playing")).catch(() => {});
      } else v.pause();
    }), { threshold: 0.35 });
    clips.forEach((c) => io.observe(c));
  }
  /* hero: crossfading stack of featured loops */
  const stack = document.querySelector<HTMLElement>("[data-stack]");
  if (!stack) return;
  const items = [...stack.querySelectorAll<HTMLElement>(".stack__item")];
  const label = document.querySelector<HTMLElement>("[data-stack-label]");
  const dots = [...document.querySelectorAll<HTMLElement>("[data-stack-dot]")];
  let i = -1, timer = 0;
  const load = (n: number) => { const v = items[n]?.querySelector("video"); if (v && !v.getAttribute("src")) { v.src = v.dataset.src || ""; v.preload = "auto"; } return v; };
  const go = (n: number) => {
    const prev = items[i];
    i = (n + items.length) % items.length;
    const it = items[i], v = load(i);
    if (v) { v.currentTime = 0; v.play().catch(() => {}); }
    it.classList.add("on"); prev?.classList.remove("on");
    setTimeout(() => prev?.querySelector("video")?.pause(), 900);
    if (label) label.textContent = it.dataset.title || "";
    dots.forEach((d, k) => d.classList.toggle("on", k === i));
    load(i + 1 < items.length ? i + 1 : 0);
    clearTimeout(timer); timer = window.setTimeout(() => go(i + 1), reduce ? 6000 : 4200);
  };
  dots.forEach((d, k) => d.addEventListener("click", () => go(k)));
  go(0);
  document.addEventListener("astro:before-swap", () => clearTimeout(timer), { once: true });
}

/* filters for reels / photos / work */
function initFilters() {
  document.querySelectorAll<HTMLElement>("[data-filters]").forEach((bar) => {
    const target = document.querySelector(bar.dataset.filters!)!;
    bar.addEventListener("click", (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-f]");
      if (!b) return;
      bar.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const f = b.dataset.f!;
      target.querySelectorAll<HTMLElement>("[data-cat]").forEach((el) => {
        el.hidden = f !== "all" && !el.dataset.cat!.split("|").includes(f);
      });
      ScrollTrigger.refresh();
    });
  });
}

/* photo lightbox with keys + swipe */
function initLightbox() {
  const lb = document.querySelector<HTMLElement>(".lightbox");
  if (!lb) return;
  const img = lb.querySelector("img")!;
  const label = lb.querySelector(".lightbox__label")!;
  let list: HTMLElement[] = [], i = 0;
  const show = (n: number) => {
    i = (n + list.length) % list.length;
    const f = list[i];
    img.src = f.dataset.full!; img.alt = f.dataset.alt || "";
    label.textContent = `${f.dataset.alt}  ·  ${i + 1} / ${list.length}`;
  };
  document.querySelectorAll<HTMLElement>(".masonry figure").forEach((f) => f.addEventListener("click", () => {
    list = [...document.querySelectorAll<HTMLElement>(".masonry figure:not([hidden])")];
    show(list.indexOf(f)); lb.classList.add("open"); lenis?.stop();
  }));
  const close = () => { lb.classList.remove("open"); lenis?.start(); };
  lb.querySelector("[data-prev]")?.addEventListener("click", () => show(i - 1));
  lb.querySelector("[data-next]")?.addEventListener("click", () => show(i + 1));
  lb.querySelector("[data-close]")?.addEventListener("click", close);
  lb.addEventListener("click", (e) => { if (e.target === lb) close(); });
  addEventListener("keydown", (e) => {
    if (!lb.classList.contains("open")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowRight") show(i + 1);
    if (e.key === "ArrowLeft") show(i - 1);
  });
  let x0 = 0;
  lb.addEventListener("touchstart", (e) => (x0 = e.touches[0].clientX), { passive: true });
  lb.addEventListener("touchend", (e) => { const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1)); });
}

/* WhatsApp-first contact form */
function initContact() {
  const f = document.querySelector<HTMLFormElement>("[data-wa-form]");
  if (!f) return;
  f.addEventListener("submit", (e) => {
    e.preventDefault();
    const d = new FormData(f);
    const msg = `Hi Kalakar Frames! I'm ${d.get("name")}${d.get("business") ? ` from ${d.get("business")}` : ""}.\nI need: ${d.get("need")}\n${d.get("message") || ""}`.trim();
    const url = `https://wa.me/${f.dataset.waForm}?text=${encodeURIComponent(msg)}`;
    const out = f.querySelector<HTMLAnchorElement>("[data-wa-out]");
    if (out) { out.href = url; out.hidden = false; }
    window.open(url, "_blank", "noopener");
  });
}

function init() {
  initReveal(); initHeader(); initScrollFx(); initClips(); initFilters(); initLightbox(); initContact();
  requestAnimationFrame(() => ScrollTrigger.refresh());
}

document.addEventListener("astro:before-swap", () => { ScrollTrigger.getAll().forEach((t) => t.kill()); document.body.classList.remove("menu-open"); });
document.addEventListener("astro:after-swap", () => { lenis?.scrollTo(0, { immediate: true }); lenis?.start(); });
document.addEventListener("astro:page-load", init);
