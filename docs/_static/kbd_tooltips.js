document.addEventListener("DOMContentLoaded", () => {
  const kbdMap = {
    "LMB": "Left Mouse Button",
    "MMB": "Middle Mouse Button",
    "RMB": "Right Mouse Button",
    "Alt": "Alt / Option"
  };

  document.querySelectorAll("kbd.kbd").forEach((el) => {
    const label = el.textContent.trim();
    if (kbdMap[label]) {
      el.setAttribute("data-tooltip", kbdMap[label]);
    }
  });
});
