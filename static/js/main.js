// CropVision Frontend Interactivity

document.addEventListener("DOMContentLoaded", () => {
  // Password show/hide toggle buttons
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      if (!input) return;
      const showLabel = btn.getAttribute("data-show") || "Show";
      const hideLabel = btn.getAttribute("data-hide") || "Hide";
      if (input.type === "password") {
        input.type = "text";
        btn.textContent = hideLabel;
      } else {
        input.type = "password";
        btn.textContent = showLabel;
      }
    });
  });

  // Simple Mode Step-by-Step Wizard
  const wizardSteps = document.querySelectorAll(".wizard-step");
  if (wizardSteps.length > 0) {
    let currentStep = 0;
    const progressEl = document.getElementById("wizardProgress");
    const stepIndicator = document.getElementById("wizardStepLabel");

    const showStep = (idx) => {
      wizardSteps.forEach((el, i) => {
        el.classList.toggle("active", i === idx);
      });
      const pct = Math.round(((idx + 1) / wizardSteps.length) * 100);
      if (progressEl) progressEl.style.width = pct + "%";
      if (stepIndicator) stepIndicator.textContent = `${idx + 1} / ${wizardSteps.length}`;
    };

    document.querySelectorAll("[data-wizard-next]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (currentStep < wizardSteps.length - 1) {
          currentStep++;
          showStep(currentStep);
        }
      });
    });

    document.querySelectorAll("[data-wizard-prev]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (currentStep > 0) {
          currentStep--;
          showStep(currentStep);
        }
      });
    });

    showStep(0);
  }
});
