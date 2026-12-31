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
    if (u.noise) fact(dl, "Noise level", u.noise);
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

  // An offer that comes with a link, such as ?utm_source=discord. This browser remembers it until the offer ends, so it
  // still applies when the buyer comes back later. The payment service decides the real discount when an order is placed.
  var landed = (new URLSearchParams(location.search).get("utm_source") || "").toLowerCase();

  function store(where, key, value) {
    try {
      if (value === undefined) return window[where].getItem(key) || "";
      if (value) window[where].setItem(key, value);
      else window[where].removeItem(key);
    } catch (e) { /* storage is switched off: the offer then lasts for this page only */ }
    return value || "";
  }

  if (/^[a-z0-9][a-z0-9.-]{0,39}$/.test(landed)) store("sessionStorage", "hr-from", landed);
  else landed = store("sessionStorage", "hr-from");

  function myOffer(st) {
    if (!st) return null;
    var o = st.offer;
    if (!o || !(o.percent > 0 && o.percent <= 50) || typeof o.source !== "string") {
      store("localStorage", "hr-offer", "");
      return null;
    }
    if (landed === o.source) store("localStorage", "hr-offer", o.source);
    else if (store("localStorage", "hr-offer") !== o.source) return null;
    return {
      source: o.source, name: o.source.charAt(0).toUpperCase() + o.source.slice(1), percent: o.percent,
      starts: o.starts, ends: o.ends, active: st.now >= o.starts && st.now < o.ends,
    };
  }

  // Dates in the shop's own time zone, so everyone reads the same day.
  function when(seconds, options) {
    options.timeZone = "America/Indiana/Indianapolis";
    return new Intl.DateTimeFormat("en-US", options).format(new Date(seconds * 1000));
  }

  function drawOffer(st) {
    var bar = document.getElementById("offer-bar");
    if (!bar) return;
    var o = myOffer(st);
    bar.hidden = !o;
    if (!o) return;
    var day = { month: "long", day: "numeric" };
    var first = when(o.starts, day), final = when(o.ends - 60, day);
    bar.textContent = o.active
      ? o.name + " offer: buy two machines in one order and " + o.percent + "% comes off the total at checkout. Ends " + final + " at " + when(o.ends - 60, { hour: "numeric", minute: "2-digit" }) + " Eastern."
      : o.name + " offer saved. Buy two machines in one order " + (first === final ? "on " + first : "from " + first + " to " + final) + " and " + o.percent + "% comes off the total at checkout.";
  }

  // The bar at the top once the store has opened. It never says orders are open when they are not.
  function drawNotice(st) {
    var bar = document.getElementById("live-notice");
    if (!bar) return;
    bar.textContent = st && st.open ? "The store is now live and accepting orders" : "Ordering is paused right now. Please check back soon.";
  }

  function apply(st) {
    last = st;
    loaded = true;
    drawLists(st);
    drawOffer(st);
    drawNotice(st);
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
    offer: myOffer,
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
