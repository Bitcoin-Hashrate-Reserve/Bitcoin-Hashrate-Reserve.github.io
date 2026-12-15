/* Shows each machine's price in XBT, worked out from the live xbt.live rate.
   Each price element carries the machine's steady value in data-peg. */
(function () {
  var els = document.querySelectorAll("[data-peg]");
  if (!els.length || !window.fetch) return;

  var FEED = "https://xbt.live/api/v1/prices";
  var REFRESH_MS = 60 * 1000;        // ask once a minute
  var MAX_AGE_S = 30 * 60;           // ignore a rate older than 30 minutes
  var lastGood = 0;

  function setAll(fn) {
    for (var i = 0; i < els.length; i++) fn(els[i]);
  }

  function unavailable() {
    if (Date.now() - lastGood < MAX_AGE_S * 1000) return; // keep the recent price
    setAll(function (el) { el.textContent = "Price unavailable right now"; });
  }

  function load() {
    fetch(FEED, { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error("feed");
        return r.json();
      })
      .then(function (d) {
        var usd = Number(d && d.USD);
        if (!(usd > 0)) throw new Error("rate");
        var t = Number(d.time);
        if (t > 0) {
          if (t > 1e12) t = t / 1000;                       // milliseconds
          if (Date.now() / 1000 - t > MAX_AGE_S) throw new Error("stale");
        }
        lastGood = Date.now();
        setAll(function (el) {
          var peg = Number(el.getAttribute("data-peg"));
          el.textContent = (peg / usd).toFixed(4) + " XBT";
        });
      })
      .catch(unavailable);
  }

  load();
  setInterval(load, REFRESH_MS);
})();
