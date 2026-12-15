/* Live price, stock and Buy buttons on every page, read from the shop's own payment service.
   The address below is fixed on purpose: nothing in a link or a form can point the shop at another server. */
(function () {
  "use strict";
  var PAY = "https://pay.hashrate-reserve.shop";
  var PRELAUNCH = document.documentElement.getAttribute("data-prelaunch") === "1";
  var listeners = [];
  var last = null;

  function all(sel) {
    return Array.prototype.slice.call(document.querySelectorAll(sel));
  }

  function setBadge(el, text, kind) {
    el.textContent = text;
    el.className = "stock " + kind;
  }

  function setBuy(el, text, enabled) {
    el.textContent = text;
    el.classList.toggle("disabled", !enabled);
    el.setAttribute("aria-disabled", enabled ? "false" : "true");
  }

  function apply(st) {
    last = st;
    all("[data-price]").forEach(function (el) {
      var m = st && st.models && st.models[el.getAttribute("data-price")];
      el.textContent = m && m.price_xbt ? m.price_xbt + " XBT" : "Price unavailable right now";
    });
    all("[data-stock]").forEach(function (el) {
      var m = st && st.models && st.models[el.getAttribute("data-stock")];
      if (!st || !m) return setBadge(el, PRELAUNCH ? "Coming soon" : "Ordering is paused", PRELAUNCH ? "soon" : "out");
      if (!st.open) return setBadge(el, PRELAUNCH && m.available === 0 ? "Coming soon" : "Ordering is paused", PRELAUNCH ? "soon" : "out");
      if (m.available > 0) return setBadge(el, "In stock", "in");
      setBadge(el, PRELAUNCH ? "Coming soon" : "Sold out", PRELAUNCH ? "soon" : "out");
    });
    all("[data-buy]").forEach(function (el) {
      var m = st && st.models && st.models[el.getAttribute("data-buy")];
      if (!st || !m || !st.open) return setBuy(el, PRELAUNCH ? "Coming soon" : "Ordering is paused", false);
      if (m.available > 0) return setBuy(el, "Buy now", true);
      setBuy(el, PRELAUNCH ? "Coming soon" : "Sold out", false);
    });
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
    onStatus: function (fn) {
      listeners.push(fn);
      if (last !== null) fn(last);
    },
    refresh: load,
  };

  load();
  setInterval(load, 60000);
})();
