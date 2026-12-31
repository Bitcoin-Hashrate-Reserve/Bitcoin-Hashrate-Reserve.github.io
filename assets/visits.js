/* Counts page visits, clicks and checkout steps for this shop only, on the shop's own payment service.
   No cookies and no outside company. What is sent: the page, the site that linked here, what was clicked, and a random
   number that lasts for one visit in one tab. Never sent: anything typed, an order link, or who you are.
   Turn it off with the button on the Privacy page, or with your browser's Do Not Track setting. */
(function () {
  "use strict";
  var S = window.HRShop;
  if (!S) return;
  var IDLE = 30 * 60 * 1000;
  var page = document.documentElement.getAttribute("data-page") || location.pathname;
  var query = new URLSearchParams(location.search);
  var unit = (query.get("id") || query.get("unit") || "").toUpperCase();
  var formSent = false;

  function read(store, key) {
    try { return window[store].getItem(key) || ""; } catch (e) { return ""; }
  }

  function write(store, key, value) {
    try {
      if (value) window[store].setItem(key, value);
      else window[store].removeItem(key);
      return true;
    } catch (e) { return false; }
  }

  function dnt() {
    return navigator.doNotTrack === "1" || window.doNotTrack === "1";
  }

  function off() {
    return dnt() || read("localStorage", "hr-count") === "off";
  }

  // The number for this visit. A tab left alone for half an hour starts a new one.
  function visit(fresh) {
    if (off()) return "";
    var parts = read("sessionStorage", "hr-visit").split(":");
    var id = /^[0-9a-f]{32}$/.test(parts[0]) && Date.now() - Number(parts[1]) < IDLE ? parts[0] : "";
    if (!id) {
      if (!window.crypto || !crypto.getRandomValues) return "";
      id = Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(16)), function (b) { return (b + 256).toString(16).slice(1); }).join("");
      if (fresh) fresh.is = true;
    }
    return write("sessionStorage", "hr-visit", id + ":" + Date.now()) ? id : "";
  }

  function send(kind, extra) {
    var fresh = {};
    var id = visit(fresh);
    if (!id) return;
    if (fresh.is && kind !== "view") send("view");
    var data = { v: id, k: kind, p: page };
    if (S.isCode(unit)) data.u = unit;
    for (var key in extra || {}) data[key] = extra[key];
    // Sent as plain text so the browser needs no extra request first. It still goes out while the next page is opening.
    fetch(S.pay + "/v1/visit", { method: "POST", body: JSON.stringify(data), keepalive: true, credentials: "omit", cache: "no-store" }).catch(function () {});
  }

  function source() {
    var tag = (query.get("utm_source") || "").toLowerCase();
    if (/^[a-z0-9][a-z0-9.-]{0,79}$/.test(tag)) return tag;
    try {
      var host = new URL(document.referrer).hostname;
      return host === location.hostname ? "" : host;
    } catch (e) { return ""; }
  }

  function view() {
    var from = source();
    send("view", from ? { r: from } : {});
  }

  function words(node) {
    return (node.getAttribute("aria-label") || node.textContent || "").replace(/\s+/g, " ").trim().slice(0, 60);
  }

  // Where a link goes: a unit's code, a page of this site, or the name of another site.
  function goes(a) {
    if (a.protocol === "mailto:") return "email";
    if (a.hostname !== location.hostname) return a.hostname.replace(/^www\./, "");
    var q = new URLSearchParams(a.search);
    var code = (q.get("id") || q.get("unit") || "").toUpperCase();
    return S.isCode(code) ? (a.pathname === "/checkout/" ? "Checkout, " : "Unit ") + code : a.pathname;
  }

  document.addEventListener("click", function (e) {
    var hit = e.target.closest && e.target.closest("a[href], button, summary");
    if (!hit || hit.id === "count-toggle") return;
    var link = hit.tagName === "A";
    if (link && hit.classList.contains("skip")) return;
    var dest = link ? goes(hit) : "";
    send("click", { l: hit.classList.contains("unit-photo") ? "Unit photo" : hit.classList.contains("brand") ? "Logo" : words(hit) || dest, d: dest });
  });

  var form = document.getElementById("co-form");
  if (form) {
    form.addEventListener("input", function (e) {
      if (formSent || !e.isTrusted || e.target.name === "second") return;
      formSent = true;
      send("form");
    });
  }

  // The on and off button on the Privacy page.
  var toggle = document.getElementById("count-toggle");
  var state = document.getElementById("count-state");
  function draw() {
    toggle.hidden = dnt();
    toggle.textContent = off() ? "Count my visits" : "Do not count my visits";
    state.textContent = dnt() ? "Your browser asks not to be tracked, so your visits are not counted."
      : off() ? "Your visits from this browser are not counted." : "Visits from this browser are counted.";
  }
  if (toggle && state) {
    toggle.addEventListener("click", function () {
      var turnOff = !off();
      if (!write("localStorage", "hr-count", turnOff ? "off" : "")) {
        state.textContent = "This browser does not let the site remember your choice.";
        return;
      }
      if (turnOff) write("sessionStorage", "hr-visit", "");
      draw();
    });
    draw();
  }

  window.HRVisit = { id: function () { return visit(); } };

  // A page opened in a background tab counts once somebody looks at it.
  if (document.visibilityState === "visible") view();
  else document.addEventListener("visibilitychange", function first() {
    if (document.visibilityState !== "visible") return;
    document.removeEventListener("visibilitychange", first);
    view();
  });
})();
