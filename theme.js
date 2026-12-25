(function () {
  "use strict";
  var key = "readiness-theme";
  var theme = "light";
  try { if (localStorage.getItem(key) === "dark") theme = "dark"; } catch (_) {}
  document.documentElement.dataset.theme = theme;
  function setTheme(next) {
    document.documentElement.dataset.theme = next;
    var button = document.getElementById("theme-toggle");
    if (button) {
      button.textContent = next === "dark" ? "Light mode" : "Dark mode";
      button.setAttribute("aria-label", next === "dark" ? "Switch to light mode" : "Switch to dark mode");
      button.setAttribute("aria-pressed", String(next === "dark"));
    }
    try { localStorage.setItem(key, next); } catch (_) {}
  }
  document.addEventListener("DOMContentLoaded", function () {
    var button = document.getElementById("theme-toggle");
    if (button) {
      button.hidden = false;
      setTheme(document.documentElement.dataset.theme);
      button.addEventListener("click", function () { setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark"); });
    }
    var print = document.getElementById("print-report");
    if (print) print.addEventListener("click", function () { window.print(); });
  });
})();