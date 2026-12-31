/* The order page: payment details, countdown and live status for one order, found by its private link code. */
(function () {
  "use strict";
  var root = document.getElementById("order");
  if (!root || !window.HRShop) return;

  var id = new URLSearchParams(location.search).get("id") || "";
  var contact = root.getAttribute("data-contact") || "";
  var $ = function (x) { return document.getElementById(x); };
  var clockOffset = 0; // server time minus this device's time, in seconds
  var order = null;
  var timer = null;
  var qrFor = "";

  function lede(text) { $("od-lede").textContent = text; }

  function help() {
    return contact ? " Questions? Email " + contact + "." : "";
  }

  function drawQr(address) {
    if (qrFor === address || !window.qrcode) return;
    qrFor = address;
    try {
      var qr = window.qrcode(0, "M");
      qr.addData(address);
      qr.make();
      $("od-qr").innerHTML = qr.createSvgTag({ cellSize: 5, margin: 2, scalable: true });
    } catch (e) {
      $("od-qr").textContent = "";
    }
  }

  function tick() {
    if (!order || order.state !== "waiting") {
      $("od-timer").textContent = "";
      return;
    }
    var left = order.expires - (Math.floor(Date.now() / 1000) + clockOffset);
    if (left <= 0) {
      $("od-timer").textContent = "The price hold has ended. Checking for your payment.";
      return;
    }
    var m = Math.floor(left / 60), s = left % 60;
    $("od-timer").textContent = "Price held for " + m + ":" + (s < 10 ? "0" : "") + s;
  }

  function render(o) {
    order = o;
    clockOffset = o.now - Math.floor(Date.now() / 1000);
    var steps = ["waiting", "seen", "paid", "shipped"];
    var at = steps.indexOf(o.state);

    var names = (o.units || []).map(function (u) { return u.model_name + ", unit " + u.code; });
    if (!names.length) names = [o.unit ? o.model_name + ", unit " + o.unit : o.qty + " x " + o.model_name];
    $("od-item-label").textContent = names.length > 1 ? "Items" : "Item";
    $("od-item").textContent = names.join("\n");
    $("od-discount-row").hidden = !o.discount_percent;
    if (o.discount_percent) $("od-discount").textContent = o.discount_percent + "% off " + o.full_xbt + " XBT";
    $("od-amount").textContent = o.amount_xbt;
    $("od-amount2").textContent = o.amount_xbt;
    $("od-address").textContent = o.address;
    $("od-facts").hidden = false;
    $("od-foot").hidden = false;

    $("od-again").hidden = ["expired", "cancelled", "refunded"].indexOf(o.state) < 0;
    $("od-pay").hidden = o.state !== "waiting";
    if (o.state === "waiting") drawQr(o.address);

    $("od-track").hidden = at < 0;
    Array.prototype.forEach.call($("od-track").children, function (li, i) {
      li.className = i < at ? "done" : i === at ? "now" : "";
    });

    var showConf = o.state === "seen" || o.state === "paid";
    $("od-conf-row").hidden = !showConf;
    $("od-conf").textContent = Math.min(o.confirmations, o.confirmations_needed) + " of " + o.confirmations_needed;
    $("od-track-row").hidden = !(o.state === "shipped" && o.tracking);
    $("od-tracking").textContent = o.tracking || "";

    var text = {
      waiting: "Send your payment to finish this order.",
      seen: "We can see your payment. Your price is locked, and the order is paid once the network confirms it.",
      paid: "Payment confirmed. Thank you. We will email you when your order ships.",
      shipped: "Your order is on its way.",
      expired: "This order ended before a payment arrived, so nothing was charged. You are welcome to start a new order. If you did send a payment, we will see it and contact you." + help(),
      attention: "We need to check something on this order and will email you shortly. Your payment is safe." + help(),
      cancelled: "This order was cancelled." + help(),
      refunded: "This order was refunded." + help(),
    };
    lede(text[o.state] || "");
    tick();
  }

  function load() {
    fetch(window.HRShop.pay + "/v1/orders/" + encodeURIComponent(id), { cache: "no-store" })
      .then(function (r) {
        if (r.status === 404) throw new Error("missing");
        if (!r.ok) throw new Error("down");
        return r.json();
      })
      .then(function (o) {
        render(o);
        var again = { waiting: 10000, seen: 20000, paid: 120000, attention: 120000 }[o.state];
        if (again) setTimeout(load, again);
      })
      .catch(function (e) {
        if (e.message === "missing") {
          lede("We could not find that order. Check that you opened the full link from your email." + help());
          return;
        }
        if (!order) lede("The shop could not be reached right now. This page will keep trying.");
        setTimeout(load, 20000);
      });
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-copy]");
    if (!b || !navigator.clipboard) return;
    navigator.clipboard.writeText($(b.getAttribute("data-copy")).textContent).then(function () {
      var old = b.textContent;
      b.textContent = "Copied";
      setTimeout(function () { b.textContent = old; }, 1500);
    });
  });

  if (!/^[A-Za-z0-9_-]{20,64}$/.test(id)) {
    lede("This page shows one order. Open the link from your order email to see yours." + help());
    return;
  }
  timer = setInterval(tick, 1000);
  load();
})();
