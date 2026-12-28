/* The checkout form: sends the order for one unit to the shop's payment service and moves on to the order page. */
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
  var COUNTRY_NAMES = { US: "United States", CA: "Canada", GB: "United Kingdom", AU: "Australia", NZ: "New Zealand", IE: "Ireland" };
  var code = (new URLSearchParams(location.search).get("unit") || "").toUpperCase();
  var status = null;
  var sending = false;

  function show(el, text) {
    el.textContent = text;
    el.hidden = !text;
  }

  function stop(text) {
    show(closed, text);
    summary.textContent = "";
    submit.disabled = true;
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
    summary.textContent = u.price_xbt + " XBT today, shipping included. The exact amount locks for " + st.lock_minutes + " minutes when you continue.";
    submit.disabled = sending || !state.buy;
  }

  S.onStatus(function (st) {
    status = st;
    render();
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sending || submit.disabled) return;
    show(error, "");
    var data = { unit: code };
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
