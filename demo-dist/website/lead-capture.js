const TRADIE_CONFIG = {
  "crmApiUrl": "http://localhost:8787/api/leads",
  "bookingUrl": "https://cal.com/apex-ridge-roofing/site-inspection",
  "phone": "+61 400 123 456",
  "services": {
    "Roof Restoration": {
      "min": 3200,
      "max": 7500
    },
    "Colorbond Roof Replacement": {
      "min": 14000,
      "max": 32000
    },
    "Emergency Roof Leak Repairs": {
      "min": 450,
      "max": 1800
    },
    "Gutter & Fascia Replacement": {
      "min": 2400,
      "max": 6000
    }
  }
};

function getUtmParams() {
  const params = new URLSearchParams(window.location.search);
  return {
    utm_source: params.get("utm_source") || "direct",
    utm_medium: params.get("utm_medium") || "website",
    utm_campaign: params.get("utm_campaign") || "organic",
    landing_page: window.location.pathname
  };
}

function initEstimator() {
  const svcEl = document.getElementById("est-service");
  const sizeEl = document.getElementById("est-size");
  const outEl = document.getElementById("est-output");
  if (!svcEl || !sizeEl || !outEl) return;

  const multipliers = { small: 0.85, medium: 1.0, large: 1.35 };
  const update = () => {
    const svc = TRADIE_CONFIG.services[svcEl.value] || { min: 500, max: 3000 };
    const mult = multipliers[sizeEl.value] || 1.0;
    const low = Math.round((svc.min * mult) / 50) * 50;
    const high = Math.round((svc.max * mult) / 50) * 50;
    outEl.textContent = `$${low.toLocaleString()} – $${high.toLocaleString()}`;
  };
  svcEl.addEventListener("change", update);
  sizeEl.addEventListener("change", update);
  update();
}

function initLeadForms() {
  document.querySelectorAll("form[data-lead-form]").forEach((form) => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const statusEl = form.querySelector(".form-status");
      const btn = form.querySelector("button[type='submit']");
      const data = Object.fromEntries(new FormData(form).entries());

      if (!data.name || !data.phone) {
        statusEl.className = "form-status err";
        statusEl.textContent = "Please enter your name and phone number.";
        return;
      }

      btn.disabled = true;
      btn.textContent = "Sending...";
      const payload = { ...data, ...getUtmParams() };

      try {
        const res = await fetch(TRADIE_CONFIG.crmApiUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        if (!res.ok) throw new Error("CRM returned " + res.status);
        form.reset();
        statusEl.className = "form-status ok";
        statusEl.innerHTML =
          "Quote request received! We'll be in touch shortly. " +
          (TRADIE_CONFIG.bookingUrl
            ? `<a href="${TRADIE_CONFIG.bookingUrl}" target="_blank" style="text-decoration:underline;">Book an inspection slot now &rarr;</a>`
            : "");
      } catch (err) {
        statusEl.className = "form-status err";
        statusEl.innerHTML =
          `Could not reach the booking server right now. Please call us directly on <a href="tel:${TRADIE_CONFIG.phone}" style="text-decoration:underline;">${TRADIE_CONFIG.phone}</a>.`;
      } finally {
        btn.disabled = false;
        btn.textContent = "Get My Free Quote";
      }
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initEstimator();
  initLeadForms();
});
