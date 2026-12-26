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

/* ---------- Startseite: die Woche im Raum ----------
   Die Bühne (assets/buehne.build.js) wird nur geladen, wenn das Gerät sie trägt und niemand weniger Bewegung
   oder Datensparen eingestellt hat. Die Entscheidung fällt vor dem ersten Bild, damit nichts springt.
   Auswahl, Regler und Themen bleiben im geöffneten Fenster: Nichts wird übertragen oder gespeichert. */
(function () {
  var d = document.documentElement;
  var voll = "WebGL2RenderingContext" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches &&
    !(navigator.connection && navigator.connection.saveData) && !/[?&]modus=(stehend|kurz)\b/.test(location.search);
  if (voll) d.classList.add("woche-voll");
  document.addEventListener("DOMContentLoaded", function () {
    var w = document.querySelector(".woche");
    if (!w) return;
    function melde(name, detail) { document.dispatchEvent(new CustomEvent(name, { detail: detail })); }
    function alle(sel) { return Array.prototype.slice.call(w.querySelectorAll(sel)); }
    var felder = alle(".wahl input"), ids = felder.map(function (i) { return i.value; });
    var netzwahl = document.getElementById("netzwahl"), zeilen = alle(".tafel tbody tr");
    function setze(id) {
      var nr = ids.indexOf(id);
      if (nr < 0) return;
      d.setAttribute("data-format", id);
      felder.forEach(function (i) { i.checked = i.value === id; });
      zeilen.forEach(function (tr, i) { tr.classList.toggle("ist-gewaehlt", i === nr); });
      if (netzwahl) { netzwahl.value = nr; netzwahl.setAttribute("aria-valuetext", zeilen[nr] ? zeilen[nr].querySelector(".tafel__fmt a").textContent : id); }
      melde("lab:format", id);
    }
    w.addEventListener("change", function (e) { if (e.target.name === "ausgangslage") setze(e.target.value); });
    if (netzwahl) netzwahl.addEventListener("input", function () { setze(ids[+netzwahl.value]); });
    zeilen.forEach(function (tr, i) { tr.addEventListener("click", function (e) { if (!e.target.closest("a")) setze(ids[i]); }); });
    setze(ids[0]);
    var oeffnung = document.getElementById("oeffnung");
    if (oeffnung) oeffnung.addEventListener("input", function () { melde("lab:oeffnung", oeffnung.value / 100); });
    w.addEventListener("click", function (e) {
      var t = e.target.closest(".thema");
      if (!t) return;
      var an = t.getAttribute("aria-pressed") !== "true", platz = an ? +t.getAttribute("data-platz") : -1;
      alle(".thema").forEach(function (b) { b.setAttribute("aria-pressed", b === t && an ? "true" : "false"); });
      alle(".platz").forEach(function (p) { p.classList.toggle("ist-licht", +p.getAttribute("data-platz") === platz); });
      melde("lab:platz", platz);
    });
    var ruhe = document.getElementById("ruhe");
    if (ruhe) ruhe.addEventListener("click", function () {
      var an = ruhe.getAttribute("aria-pressed") !== "true";
      ruhe.setAttribute("aria-pressed", an ? "true" : "false");
      melde("lab:ruhe", an);
    });
    if (!voll) return;
    function lade() {
      var s = document.createElement("script");
      s.src = w.getAttribute("data-buehne");
      s.onerror = function () { d.classList.remove("woche-voll"); };
      document.head.appendChild(s);
    }
    // Erst nach dem Laden der Seite und nach der Einstiegsbewegung der Lücken-Grafik, damit die Übernahme nicht springt
    function warte() { window.setTimeout(lade, Math.max(0, 1300 - performance.now())); }
    if (document.readyState === "complete") warte(); else window.addEventListener("load", warte);
  });
})();
