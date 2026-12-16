/* Units for sale, their live XBT prices and their photos, read from the shop's own payment service.
   The address below is fixed on purpose: nothing in a link or a form can point the shop at another server.
   Everything the service sends is placed on the page as plain text, never as HTML. */
(function () {
  "use strict";
  var PAY = "https://pay.hashrate-reserve.shop";
  var PRELAUNCH = document.documentElement.getAttribute("data-prelaunch") === "1";
  var PHOTO = /^\/v1\/photos\/[0-9a-f]{24}\.jpg$/;
  var CODE = /^[A-Z]{2}-\d{3,5}$/;
  var SHORT = { "kd-box": "KD-Box", "hs-box": "HS-Box" };
  var listeners = [];
  var last = null;
  var loaded = false;

  function all(sel) {
    return Array.prototype.slice.call(document.querySelectorAll(sel));
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function photoUrl(path) {
    return typeof path === "string" && PHOTO.test(path) ? PAY + path : "";
  }

  function shortName(u) {
    return SHORT[u.model] || u.model_name || "Machine";
  }

  function unitTitle(u) {
    return shortName(u) + ", unit " + u.code;
  }

  function unitLink(u) {
    return "/shop/unit/?id=" + encodeURIComponent(u.code);
  }

  // What the badge on a unit says, and whether it can be bought right now.
  function unitState(u, st) {
    if (!st || !st.open) return { text: "Ordering is paused", kind: "out", buy: false };
    if (u.state !== "available") return { text: "Reserved", kind: "out", buy: false };
    if (!u.price_xbt) return { text: "Price unavailable", kind: "out", buy: false };
    return { text: "Available", kind: "in", buy: true };
  }

  function unitsOf(st, model) {
    return ((st && st.units) || []).filter(function (u) {
      return CODE.test(u.code) && (!model || u.model === model);
    });
  }

  function fact(dl, label, value) {
    var row = el("div");
    row.appendChild(el("dt", "", label));
    row.appendChild(el("dd", "", value));
    dl.appendChild(row);
  }

  function card(u, st) {
    var li = el("li", "card unit-card");
    var tile = el("a", "unit-photo");
    tile.href = unitLink(u);
    tile.tabIndex = -1;
    tile.setAttribute("aria-hidden", "true");
    var src = photoUrl(u.photos && u.photos[0]);
    if (src) {
      var img = el("img");
      img.src = src;
      img.alt = "";
      img.loading = "lazy";
      img.width = 800;
      img.height = 600;
      tile.appendChild(img);
    } else {
      tile.classList.add("empty");
      tile.appendChild(el("span", "", shortName(u)));
    }
    li.appendChild(tile);

    var s = unitState(u, st);
    li.appendChild(el("span", "stock on-photo " + s.kind, s.text));
    var body = el("div", "card-body");
    var h = el("h3");
    var a = el("a", "", unitTitle(u));
    a.href = unitLink(u);
    h.appendChild(a);
    body.appendChild(h);
    var dl = el("dl", "card-specs");
    if (u.hashrate) fact(dl, "Hashrate", u.hashrate);
    fact(dl, "Manually cleaned", u.cleaned ? "Yes" : "No");
    body.appendChild(dl);
    var foot = el("div", "unit-foot");
    foot.appendChild(el("p", "unit-price", u.price_xbt ? u.price_xbt + " XBT" : "Price unavailable"));
    var view = el("a", "button", "View unit");
    view.href = unitLink(u);
    foot.appendChild(view);
    body.appendChild(foot);
    li.appendChild(body);
    return li;
  }

  function drawLists(st) {
    all("[data-units]").forEach(function (list) {
      var model = list.getAttribute("data-units");
      var limit = Number(list.getAttribute("data-limit")) || 0;
      var units = unitsOf(st, model);
      var shown = limit ? units.slice(0, limit) : units;
      var sig = JSON.stringify([shown, st ? st.open : null]);
      if (list.getAttribute("data-sig") !== sig) {
        list.setAttribute("data-sig", sig);
        list.textContent = "";
        shown.forEach(function (u) { list.appendChild(card(u, st)); });
      }
      list.hidden = shown.length === 0;
      var name = SHORT[model] || "machine";
      var note = document.querySelector('[data-units-note="' + model + '"]');
      if (note) {
        var text = "";
        if (!st) text = PRELAUNCH ? name + " units are coming soon." : "The list of units could not be loaded right now. Please try again a little later.";
        else if (!units.length) text = PRELAUNCH ? name + " units are coming soon." : "No " + name + " units are for sale right now. New units are listed after testing.";
        note.textContent = text;
        note.hidden = !text;
      }
      var more = document.querySelector('[data-units-more="' + model + '"]');
      if (more) more.hidden = units.length <= shown.length;
    });
  }

  function apply(st) {
    last = st;
    loaded = true;
    drawLists(st);
    listeners.forEach(function (fn) { fn(st); });
  }

  function load() {
    fetch(PAY + "/v1/status", { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error("status");
        return r.json();
      })
      .then(apply)
      .catch(function () { apply(null); });
  }

  // A Buy button that is switched off must not go anywhere.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-buy]");
    if (a && a.getAttribute("aria-disabled") === "true") e.preventDefault();
  });

  window.HRShop = {
    pay: PAY,
    prelaunch: PRELAUNCH,
    el: el,
    photoUrl: photoUrl,
    unitTitle: unitTitle,
    unitState: unitState,
    unitsOf: unitsOf,
    isCode: function (c) { return typeof c === "string" && CODE.test(c); },
    onStatus: function (fn) {
      listeners.push(fn);
      if (loaded) fn(last);
    },
    refresh: load,
  };

  load();
  setInterval(load, 60000);
})();
