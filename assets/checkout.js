/* The checkout form: sends an order for one or two units to the shop's payment service and moves on to the order page.
   The totals here are what the buyer sees before ordering. The service works out the amount again and refuses the order
   if the discount shown here is not the one it would give. */
(function () {
  "use strict";
  var form = document.getElementById("co-form");
  var S = window.HRShop;
  if (!form || !S) return;

  var country = document.getElementById("co-country");
  var item = document.getElementById("co-item");
  var summary = document.getElementById("co-summary");
  var closed = document.getElementById("co-closed");
  var error = document.getElementById("co-error");
  var submit = document.getElementById("co-submit");
  var lines = document.getElementById("co-lines");
  var second = document.getElementById("co-second");
  var secondField = document.getElementById("co-second-field");
  var offerNote = document.getElementById("co-offer");
  var changed = document.getElementById("co-changed");
  var COUNTRY_NAMES = { US: "United States", CA: "Canada", GB: "United Kingdom", AU: "Australia", NZ: "New Zealand", IE: "Ireland" };
  var code = (new URLSearchParams(location.search).get("unit") || "").toUpperCase();
  var status = null;
  var sending = false;
  var drawnOptions = "";
  var shown = { units: [], percent: 0, source: "" };  // what the page last showed, sent along with the order

  function show(el, text) {
    el.textContent = text;
    el.hidden = !text;
  }

  function stop(text) {
    show(closed, text);
    summary.textContent = "";
    lines.textContent = "";
    item.hidden = false;
    secondField.hidden = true;
    submit.disabled = true;
  }

  // XBT amounts are added up as whole units of 0.00000001, so nothing is lost to rounding.
  function sats(xbt) {
    var p = String(xbt).split(".");
    return Number(p[0]) * 1e8 + Number(((p[1] || "") + "00000000").slice(0, 8));
  }

  function xbt(n) {
    return Math.floor(n / 1e8) + "." + String(n % 1e8).padStart(8, "0");
  }

  function line(label, amount, cls) {
    var row = S.el("div", cls || "");
    row.appendChild(S.el("dt", "", label));
    row.appendChild(S.el("dd", "", amount));
    lines.appendChild(row);
  }

  // The list of machines that can be added. The buyer's pick is kept while it is still available.
  function drawSecond(st, first) {
    var others = st.max_per_order >= 2 ? S.unitsOf(st).filter(function (x) { return x.code !== first.code && x.state === "available" && x.price_xbt; }) : [];
    var picked = second.value;
    var sig = JSON.stringify(others.map(function (x) { return [x.code, x.hashrate, x.price_xbt]; }));
    if (sig !== drawnOptions && !sending) {
      drawnOptions = sig;
      second.textContent = "";
      var none = S.el("option", "", "No, one machine only");
      none.value = "";
      second.appendChild(none);
      others.forEach(function (x) {
        var o = S.el("option", "", S.unitTitle(x).replace(", unit", "") + (x.hashrate ? ", " + x.hashrate : "") + ", " + Number(x.price_xbt).toFixed(2) + " XBT");
        o.value = x.code;
        second.appendChild(o);
      });
      second.value = others.some(function (x) { return x.code === picked; }) ? picked : "";
      if (picked && !second.value) show(changed, "Unit " + picked + " was just taken, so it is no longer in your order. Check the new total below.");
    }
    secondField.hidden = !others.length && !second.value;
    return S.unitsOf(st).filter(function (x) { return second.value && x.code === second.value; })[0] || null;
  }

  function drawTotal(st, units) {
    var offer = S.offer(st);
    var active = !!offer && offer.active && st.max_per_order >= 2;
    var percent = active && units.length === 2 ? offer.percent : 0;
    var full = units.reduce(function (sum, u) { return sum + sats(u.price_xbt); }, 0);
    var due = Math.ceil(full * (100 - percent) / 100);
    lines.textContent = "";
    item.hidden = true;
    units.forEach(function (u) { line(S.unitTitle(u), u.price_xbt + " XBT"); });
    if (percent) line(offer.name + " " + percent + "% off", "-" + xbt(full - due) + " XBT", "off");
    if (units.length > 1) line("Total", xbt(due) + " XBT", "total");
    show(offerNote, !active ? "" : percent ? offer.name + " offer applied: " + percent + "% off both machines."
      : offer.name + " offer: add a second machine and " + offer.percent + "% comes off both.");
    summary.textContent = "Shipping included. The exact amount locks for " + st.lock_minutes + " minutes when you continue.";
    shown = { units: units.map(function (u) { return u.code; }), percent: percent, source: active ? offer.source : "" };
  }

  function render() {
    var st = status;
    if (!S.isCode(code)) {
      item.textContent = "No unit chosen";
      return stop("Choose a unit in the shop first, then use its Buy button.");
    }
    item.textContent = "Unit " + code;
    if (!st) return stop("Ordering is paused right now. Please try again a little later.");
    if (st.countries && country.options.length !== st.countries.length) {
      country.textContent = "";
      st.countries.forEach(function (c) {
        var o = document.createElement("option");
        o.value = c;
        o.textContent = COUNTRY_NAMES[c] || c;
        country.appendChild(o);
      });
    }
    var u = S.unitsOf(st).filter(function (x) { return x.code === code; })[0];
    if (!u) return stop("Unit " + code + " is no longer for sale. Pick another unit in the shop.");
    item.textContent = S.unitTitle(u);
    var state = S.unitState(u, st);
    if (!st.open) return stop("Ordering is paused right now. Please try again a little later.");
    if (u.state !== "available" && !sending) return stop("Another buyer is paying for this unit right now. If their order is not paid in time it becomes available again.");
    if (!u.price_xbt) return stop("The price is unavailable right now. Please try again a little later.");
    show(closed, "");
    var other = drawSecond(st, u);
    drawTotal(st, other ? [u, other] : [u]);
    submit.disabled = sending || !state.buy;
  }

  S.onStatus(function (st) {
    status = st;
    render();
  });

  second.addEventListener("change", function () {
    show(changed, "");
    show(error, "");
    render();
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sending || submit.disabled) return;
    show(error, "");
    show(changed, "");
    var data = status && status.max_per_order >= 2
      ? { units: shown.units, discount: shown.percent, offer: shown.source }
      : { unit: code };
    ["name", "line1", "line2", "city", "region", "postal", "country", "email", "refund_address", "website"].forEach(function (f) {
      data[f] = (form.elements[f].value || "").trim();
    });
    var need = [["name", "your full name"], ["line1", "your street address"], ["city", "your city"], ["postal", "your ZIP code"], ["email", "your email"]];
    for (var i = 0; i < need.length; i++) {
      if (!data[need[i][0]]) {
        show(error, "Enter " + need[i][1] + ".");
        form.elements[need[i][0]].focus();
        return;
      }
    }
    // Only so a finished visit can be counted. Empty when counting is turned off.
    if (window.HRVisit) data.visit = window.HRVisit.id();
    sending = true;
    submit.disabled = true;
    submit.textContent = "Creating your order";
    fetch(S.pay + "/v1/orders", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
      .then(function (r) {
        return r.json().then(function (body) { return { ok: r.ok, body: body }; });
      })
      .then(function (res) {
        if (!res.ok || !res.body.token) throw new Error(res.body.message || "The order could not be created. Please try again.");
        location.href = "/order/?id=" + encodeURIComponent(res.body.token);
      })
      .catch(function (err) {
        sending = false;
        submit.textContent = "Continue to payment";
        var msg = err && err.message && err.message !== "Failed to fetch" ? err.message : "The shop could not be reached. Check your connection and try again.";
        show(error, msg);
        S.refresh();
        render();
      });
  });
})();
