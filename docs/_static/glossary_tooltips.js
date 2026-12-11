document.addEventListener("DOMContentLoaded", () => {
  const tooltip = document.createElement("div");
  tooltip.className = "rtd-glossary-tooltip";
  document.body.appendChild(tooltip);

  const cache = new Map();

  async function getDefinitionHTML(href) {
    if (cache.has(href)) return cache.get(href);

    const url = new URL(href, window.location.href);
    const id = decodeURIComponent(url.hash.replace(/^#/, ""));
    if (!id) return null;

    let doc = document;
    if (url.pathname !== window.location.pathname) {
      try {
        const res = await fetch(url.href);
        const text = await res.text();
        doc = new DOMParser().parseFromString(text, "text/html");
      } catch {
        return null;
      }
    }

    const dt = doc.getElementById(id);
    if (!dt) return null;

    // Walk forward to the matching <dd> sibling
    let sibling = dt.nextElementSibling;
    while (sibling && sibling.tagName !== "DD") {
      sibling = sibling.nextElementSibling;
    }

    const html = sibling ? sibling.innerHTML.trim() : null;
    cache.set(href, html);
    return html;
  }

  document.querySelectorAll('a.reference.internal[href*="#term-"]').forEach((link) => {
    link.addEventListener("mouseenter", async () => {
      const html = await getDefinitionHTML(link.getAttribute("href"));
      if (!html) return;

      tooltip.innerHTML = html;
      tooltip.style.display = "block";

      const rect = link.getBoundingClientRect();
      tooltip.style.left = `${Math.min(rect.left, window.innerWidth - 340)}px`;
      tooltip.style.top = `${rect.bottom + window.scrollY + 6}px`;
    });

    link.addEventListener("mouseleave", () => {
      tooltip.style.display = "none";
    });
  });
});
