/* Water Haulers Near Me: progressive form handling.
   Forms post to Formspree (action + data-form-endpoint). Without JavaScript the
   browser submits the form natively to Formspree. If no endpoint is set, the form
   opens the visitor's email app with a pre-filled message to hello@waterhaulersnearme.com.
   Nothing is ever reported as "sent" unless Formspree confirms it. */
(function () {
  "use strict";
  var TO = "hello@waterhaulersnearme.com";
  var SUCCESS = {
    "water-request": "Request received. We're signing up haulers in your area and will contact you when one is available.",
    "hauler-signup": "Received — we'll call or email you to confirm your service area and water types before listing.",
    "claim-form": "Received — we'll follow up to confirm your update or removal."
  };
  document.querySelectorAll("form[data-mail-subject]").forEach(function (form) {
    var status = form.querySelector(".form-status");
    form.addEventListener("submit", function (ev) {
      if (!form.reportValidity()) { ev.preventDefault(); return; }
      var endpoint = (form.getAttribute("data-form-endpoint") || form.getAttribute("action") || "").trim();
      if (/^https:\/\//.test(endpoint) && window.fetch && window.FormData) {
        ev.preventDefault();
        var btn = form.querySelector('button[type="submit"]');
        if (btn) btn.disabled = true;
        if (status) status.textContent = "Sending...";
        fetch(endpoint, { method: "POST", body: new FormData(form), headers: { "Accept": "application/json" } })
          .then(function (r) {
            if (!r.ok) throw new Error("HTTP " + r.status);
            form.reset();
            if (status) status.textContent = SUCCESS[form.id] || "Thank you. Your message was sent.";
          })
          .catch(function () {
            if (status) status.textContent = "Sorry, your message could not be sent. Please email " + TO + " or call (480) 270-4787.";
          })
          .then(function () { if (btn) btn.disabled = false; });
        return;
      }
      if (endpoint) return; /* let the browser submit natively */
      ev.preventDefault();
      var lines = [];
      form.querySelectorAll("input, select, textarea").forEach(function (el) {
        if (!el.name || el.type === "submit" || el.type === "hidden" || el.name === "_gotcha") return;
        var label = form.querySelector('label[for="' + el.id + '"]');
        lines.push((label ? label.textContent.trim() : el.name) + ": " + el.value.trim());
      });
      var subject = form.getAttribute("data-mail-subject");
      var href = "mailto:" + TO + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
      if (status) status.textContent = "Opening your email app with your message addressed to " + TO + ". If nothing opens, email " + TO + " or call (480) 270-4787.";
      window.location.href = href;
    });
  });
})();
