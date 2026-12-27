/* THE GAP Lab: Menü, Themen-Kästchen, Formatwahl. Ohne Skript bleibt alles sichtbar und bedienbar. */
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
    toggle.addEventListener("click", function (e) {
      var open = toggle.getAttribute("aria-expanded") !== "true";
      setOpen(open);
      // Per Tastatur geöffnet: Fokus in das Menü, sonst führt Tab am Menü vorbei in den Inhalt darunter
      if (open && e.detail === 0) mast.querySelector(".mast__nav a").focus();
    });
    mast.addEventListener("focusout", function (e) {
      if (e.relatedTarget && !mast.contains(e.relatedTarget)) setOpen(false);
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

  // Aufklappen am Handy (Band, Themen, Werdegang, KI-Auswertung). Ob der Knopf sichtbar ist, regelt das Stylesheet (bis 40rem)
  var klappe = function (btn, open) {
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    btn.closest("[data-klapp]").classList.toggle("is-offen", open);
  };
  document.querySelectorAll(".auf").forEach(function (btn) {
    btn.addEventListener("click", function () { klappe(btn, btn.getAttribute("aria-expanded") !== "true"); });
  });
  // Sprungadresse zu einer Person (/ueber-uns#oliver-meschkat): ihr Werdegang steht offen
  var person = document.getElementById(location.hash.slice(1));
  if (person && person.matches(".team > li")) klappe(person.querySelector(".auf"), true);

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
    // Eine Sprungadresse, die kein Format meint (#preise, #main), lässt den gewählten Reiter stehen
    var pick = function (first) {
      var id = location.hash.slice(1);
      var k = panels.findIndex(function (p) { return p && p.id === id; });
      if (k >= 0) { show(k, false); box.scrollIntoView({ block: "start" }); }
      else if (first) show(0, false);
    };
    pick(true);
    window.addEventListener("hashchange", function () { pick(false); });
  });
});
