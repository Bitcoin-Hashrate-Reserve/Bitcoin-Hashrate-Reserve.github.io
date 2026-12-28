/* One unit's own page: its photos, its details and its Buy button. */
(function () {
  "use strict";
  var S = window.HRShop;
  var root = document.getElementById("u-root");
  if (!S || !root) return;

  var $ = function (id) { return document.getElementById(id); };
  var code = (new URLSearchParams(location.search).get("id") || "").toUpperCase();
  var drawn = "";

  function missing(text) {
    root.hidden = true;
    $("u-loading").hidden = true;
    $("u-missing-text").textContent = text;
    $("u-missing").hidden = false;
  }

  function row(table, label, value) {
    var tr = S.el("tr");
    var th = S.el("th", "", label);
    th.scope = "row";
    tr.appendChild(th);
    tr.appendChild(S.el("td", "", value));
    table.appendChild(tr);
  }

  function gallery(u, title) {
    var main = $("u-main");
    var thumbs = $("u-thumbs");
    main.textContent = "";
    thumbs.textContent = "";
    var urls = (u.photos || []).map(S.photoUrl).filter(Boolean);
    if (!urls.length) {
      main.className = "gallery-main empty";
      main.appendChild(S.el("span", "", "Photos coming soon"));
      thumbs.hidden = true;
      return;
    }
    main.className = "gallery-main";
    var img = S.el("img");
    img.width = 1600;
    img.height = 1200;
    main.appendChild(img);
    function show(i) {
      img.src = urls[i];
      img.alt = "Photo " + (i + 1) + " of " + urls.length + ": " + title;
      Array.prototype.forEach.call(thumbs.children, function (li, n) {
        li.firstChild.setAttribute("aria-current", n === i ? "true" : "false");
      });
    }
    urls.forEach(function (url, i) {
      var li = S.el("li");
      var b = S.el("button");
      b.type = "button";
      b.setAttribute("aria-label", "Show photo " + (i + 1));
      var t = S.el("img");
      t.src = url;
      t.alt = "";
      t.loading = "lazy";
      b.appendChild(t);
      b.addEventListener("click", function () { show(i); });
      li.appendChild(b);
      thumbs.appendChild(li);
    });
    thumbs.hidden = urls.length < 2;
    show(0);
  }

  S.onStatus(function (st) {
    if (!S.isCode(code)) return missing("That link does not point to a unit.");
    if (!st) return missing("This unit could not be loaded right now. Please try again a little later.");
    var u = S.unitsOf(st).filter(function (x) { return x.code === code; })[0];
    if (!u) return missing("Unit " + code + " is no longer for sale.");

    var title = S.unitTitle(u);
    var state = S.unitState(u, st);
    $("u-missing").hidden = true;
    $("u-loading").hidden = true;
    root.hidden = false;
    document.title = title + " | Bitcoin Hashrate Reserve";
    $("u-crumb").textContent = title;
    $("u-title").textContent = title;
    $("u-badge").textContent = state.text;
    $("u-badge").className = "stock " + state.kind;
    $("u-price").textContent = u.price_xbt ? u.price_xbt + " XBT" : "Price unavailable right now";
    var buy = $("u-buy");
    buy.href = "/checkout/?unit=" + encodeURIComponent(u.code);
    buy.textContent = state.buy ? "Buy this unit" : state.text;
    buy.classList.toggle("disabled", !state.buy);
    buy.setAttribute("aria-disabled", state.buy ? "false" : "true");
    $("u-reserved").hidden = u.state === "available";
    $("u-model-link").href = "/shop/" + encodeURIComponent(u.model) + "/";

    // Photos and details are only redrawn when they change, so the photo being looked at stays put.
    var sig = JSON.stringify([u.photos, u.hashrate, u.hw_errors, u.noise, u.cosmetic, u.cleaned, u.extra, u.model_name]);
    if (sig === drawn) return;
    drawn = sig;
    gallery(u, title);
    var facts = $("u-facts");
    facts.textContent = "";
    row(facts, "Model", u.model_name || "");
    row(facts, "Unit", u.code);
    if (u.hashrate) row(facts, "Average hashrate", u.hashrate);
    if (u.hw_errors) row(facts, "Hardware error rate", u.hw_errors);
    if (u.noise) row(facts, "Noise", u.noise);
    if (u.cosmetic) row(facts, "Cosmetic condition", u.cosmetic);
    row(facts, "Manually cleaned", u.cleaned ? "Yes, fan blades and metal internal casing" : "No");
    (u.extra || []).forEach(function (pair) {
      if (pair && pair.length === 2) row(facts, String(pair[0]), String(pair[1]));
    });
    if (u.model === "kd-box") {
      row(facts, "Software", "Converted to mine BLAKE2b, and fully set up with our free Crossbill Mining Dashboard before we sell it");
      row(facts, "Managing it", "With Crossbill Mining Dashboard or any other tool you prefer. The original Goldshell page no longer controls it");
    }
    row(facts, "Power supply", "Not included");
  });
})();
