import "./malachi.css";

// Lightbox for any image marked [data-lb] (photography grid and case-study galleries).
const items = [...document.querySelectorAll("[data-lb]")];
if (items.length) {
  const box = document.createElement("div");
  box.className = "lb";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "Image viewer");
  box.innerHTML =
    '<img alt="" /><button class="lb-close" type="button">Close ✕</button>' +
    '<button class="lb-prev" type="button" aria-label="Previous image">←</button>' +
    '<button class="lb-next" type="button" aria-label="Next image">→</button><p class="lb-count"></p>';
  document.body.append(box);
  const img = box.querySelector("img");
  const count = box.querySelector(".lb-count");
  let i = 0;
  let opener = null;

  let set = items;
  const show = (n) => {
    i = (n + set.length) % set.length;
    const el = set[i];
    img.src = el.dataset.lb;
    img.alt = el.querySelector("img")?.alt || "";
    count.textContent = `${i + 1} / ${set.length}`;
  };
  const open = (from) => {
    opener = from;
    set = items.filter((el) => !el.closest("details:not([open])"));
    show(set.indexOf(from));
    box.classList.add("open");
    document.body.style.overflow = "hidden";
    box.querySelector(".lb-close").focus();
  };
  const close = () => {
    box.classList.remove("open");
    document.body.style.overflow = "";
    opener?.focus();
  };

  items.forEach((el) => el.addEventListener("click", () => open(el)));
  box.querySelector(".lb-close").addEventListener("click", close);
  box.querySelector(".lb-prev").addEventListener("click", () => show(i - 1));
  box.querySelector(".lb-next").addEventListener("click", () => show(i + 1));
  box.addEventListener("click", (e) => { if (e.target === box) close(); });
  let x0 = null;
  box.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    x0 = null;
    if (Math.abs(dx) > 40) show(dx < 0 ? i + 1 : i - 1);
  });
  document.addEventListener("keydown", (e) => {
    if (!box.classList.contains("open")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") show(i - 1);
    if (e.key === "ArrowRight") show(i + 1);
  });
}

// Cards whose cover is a film: play the muted loop on hover / focus.
document.querySelectorAll("[data-hover-play]").forEach((v) => {
  const card = v.closest("a");
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  card.addEventListener("mouseenter", () => v.play().catch(() => {}));
  card.addEventListener("mouseleave", () => v.pause());
});
