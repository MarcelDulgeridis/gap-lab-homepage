/* THE GAP Lab: Menü, Formatwahl. Ohne Skript bleibt alles sichtbar und bedienbar. */
document.documentElement.classList.add("js");

document.addEventListener("DOMContentLoaded", function () {
  // Menü (unter 72rem)
  var toggle = document.querySelector(".mast__toggle");
  var mast = document.querySelector(".mast");
  if (toggle && mast) {
    var setOpen = function (open) {
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Schließen" : "Menü";
      mast.classList.toggle("menu-open", open);
    };
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });
    mast.querySelectorAll(".mast__nav a").forEach(function (a) {
      a.addEventListener("click", function () { setOpen(false); });
    });
  }

  // Formatwahl (Seite Formate): Reiter mit Pfeiltasten, Sprungadresse wählt den Reiter
  document.querySelectorAll("[data-switch]").forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute("aria-controls")); });
    if (!tabs.length) return;
    box.classList.add("is-live");
    var show = function (i, focus) {
      tabs.forEach(function (t, k) {
        var on = k === i;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[k].hidden = !on;
      });
      if (focus) tabs[i].focus();
    };
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () {
        show(i, false);
        if (history.replaceState) history.replaceState(null, "", "#" + panels[i].id);
      });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
        if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
        if (e.key === "Home") n = 0;
        if (e.key === "End") n = tabs.length - 1;
        if (n !== null) { e.preventDefault(); show(n, true); }
      });
    });
    var pick = function () {
      var id = location.hash.slice(1);
      var k = panels.findIndex(function (p) { return p && p.id === id; });
      show(k >= 0 ? k : 0, false);
      if (k >= 0) box.scrollIntoView({ block: "start" });
    };
    pick();
    window.addEventListener("hashchange", pick);
  });
});
