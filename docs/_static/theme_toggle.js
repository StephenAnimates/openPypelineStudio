(function () {
  const STORAGE_KEY = "rtd-color-mode";
  const modes = ["system", "light", "dark"];

  function getResolvedTheme(mode) {
    if (mode === "system") {
      return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    }
    return mode;
  }

  function applyTheme(mode) {
    const resolved = getResolvedTheme(mode);
    document.documentElement.setAttribute("data-theme", resolved);
    document.documentElement.setAttribute("data-theme-mode", mode);
    const btn = document.getElementById("rtd-theme-toggle");
    if (btn) {
      const currentMode = mode === "system" ? `Auto (${resolved})` : mode;
      const label = `Color theme: ${currentMode}. Click to cycle theme.`;
      btn.setAttribute("aria-label", label);
      btn.title = label;
    }
  }

  const savedMode = localStorage.getItem(STORAGE_KEY) || "system";
  applyTheme(savedMode);

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if ((localStorage.getItem(STORAGE_KEY) || "system") === "system") {
      applyTheme("system");
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("rtd-theme-toggle");
    if (btn) {
      btn.addEventListener("click", () => {
        const current = localStorage.getItem(STORAGE_KEY) || "system";
        const next = modes[(modes.indexOf(current) + 1) % modes.length];
        localStorage.setItem(STORAGE_KEY, next);
        applyTheme(next);
      });
    }

    applyTheme(localStorage.getItem(STORAGE_KEY) || "system");
  });
})();
