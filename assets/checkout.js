/* The checkout form: sends the order to the shop's payment service and moves on to the order page. */
(function () {
  "use strict";
  var form = document.getElementById("co-form");
  if (!form || !window.HRShop) return;

  var model = document.getElementById("co-model");
  var qty = document.getElementById("co-qty");
  var qtyField = document.getElementById("co-qty-field");
  var country = document.getElementById("co-country");
  var summary = document.getElementById("co-summary");
  var closed = document.getElementById("co-closed");
  var error = document.getElementById("co-error");
  var submit = document.getElementById("co-submit");
  var COUNTRY_NAMES = { US: "United States", CA: "Canada", GB: "United Kingdom", AU: "Australia", NZ: "New Zealand", IE: "Ireland" };
  var status = null;
  var sending = false;

  var wanted = new URLSearchParams(location.search).get("model");
  if (wanted) {
    for (var i = 0; i < model.options.length; i++) {
      if (model.options[i].value === wanted) model.value = wanted;
    }
  }

  function show(el, text) {
    el.textContent = text;
    el.hidden = !text;
  }

  // Multiplies an XBT amount written as text by a whole number, without floating point error.
  function times(xbt, n) {
    var parts = xbt.split(".");
    var sats = BigInt(parts[0]) * 100000000n + BigInt((parts[1] || "").padEnd(8, "0").slice(0, 8));
    sats = sats * BigInt(n);
    var frac = (sats % 100000000n).toString().padStart(8, "0");
    return (sats / 100000000n).toString() + "." + frac;
  }

  function render() {
    var st = status;
    var m = st && st.models && st.models[model.value];
    if (!st || !m) {
      show(closed, "Ordering is paused right now. Please try again a little later.");
      summary.textContent = "Price unavailable right now";
      submit.disabled = true;
      return;
    }
    if (st.countries && country.options.length !== st.countries.length) {
      country.innerHTML = "";
      st.countries.forEach(function (c) {
        var o = document.createElement("option");
        o.value = c;
        o.textContent = COUNTRY_NAMES[c] || c;
        country.appendChild(o);
      });
    }
    var max = Math.max(1, Math.min(st.max_per_order || 1, m.available || 1));
    if (qty.options.length !== max) {
      var keep = qty.value;
      qty.innerHTML = "";
      for (var n = 1; n <= max; n++) {
        var o = document.createElement("option");
        o.value = String(n);
        o.textContent = String(n);
        qty.appendChild(o);
      }
      if (Number(keep) <= max) qty.value = keep;
    }
    qtyField.hidden = max < 2;

    if (!st.open) {
      show(closed, "Ordering is paused right now. Please try again a little later.");
    } else if (m.available < 1) {
      show(closed, m.name + " is not in stock right now.");
    } else {
      show(closed, "");
    }
    summary.textContent = m.price_xbt
      ? qty.value + " x " + m.name + ": " + times(m.price_xbt, Number(qty.value)) + " XBT today. The exact amount locks for " + st.lock_minutes + " minutes when you continue."
      : "Price unavailable right now";
    submit.disabled = sending || !st.open || m.available < 1 || !m.price_xbt;
  }

  window.HRShop.onStatus(function (st) {
    status = st;
    render();
  });
  model.addEventListener("change", render);
  qty.addEventListener("change", render);

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sending) return;
    show(error, "");
    var data = { model: model.value, qty: Number(qty.value) };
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
    sending = true;
    submit.disabled = true;
    submit.textContent = "Creating your order";
    fetch(window.HRShop.pay + "/v1/orders", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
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
        window.HRShop.refresh();
        render();
      });
  });
})();
