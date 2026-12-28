/**
 * static/script.js
 * Client-side progressive enhancement for the Flask Iris prediction form.
 * Every prediction comes strictly from the live Python Flask POST /api/predict endpoint.
 * Zero fake or hardcoded predictions exist in this script.
 */

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("prediction-form");
  const resetBtn = document.getElementById("reset-btn");
  const predictBtn = document.getElementById("predict-btn");
  const sampleButtons = document.querySelectorAll(".sample-btn");
  const dynamicError = document.getElementById("dynamic-error");
  const serverErrors = document.getElementById("server-errors");
  const emptyBox = document.getElementById("prediction-empty");
  const contentBox = document.getElementById("prediction-content");

  const inputIds = ["sepal_length", "sepal_width", "petal_length", "petal_width"];

  function clearErrors() {
    if (dynamicError) {
      dynamicError.classList.add("hidden");
      dynamicError.innerHTML = "";
    }
    if (serverErrors) {
      serverErrors.classList.add("hidden");
    }
  }

  function showError(messages) {
    if (!dynamicError) return;
    const listItems = messages.map((m) => `<li>${escapeHtml(String(m))}</li>`).join("");
    dynamicError.innerHTML = `<strong>Validation Error:</strong><ul>${listItems}</ul>`;
    dynamicError.classList.remove("hidden");
  }

  function escapeHtml(text) {
    const map = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" };
    return String(text ?? "").replace(/[&<>"']/g, (ch) => map[ch]);
  }

  // Fill typical dataset sample measurements
  sampleButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("sepal_length").value = btn.dataset.sl || "";
      document.getElementById("sepal_width").value = btn.dataset.sw || "";
      document.getElementById("petal_length").value = btn.dataset.pl || "";
      document.getElementById("petal_width").value = btn.dataset.pw || "";
      clearErrors();
    });
  });

  // Reset form and restore initial view
  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      inputIds.forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.value = "";
      });
      clearErrors();
      if (contentBox) {
        contentBox.classList.add("hidden");
        contentBox.innerHTML = "";
      }
      if (emptyBox) {
        emptyBox.classList.remove("hidden");
      }
    });
  }

  // Progressive enhancement: call Flask JSON API for instant result rendering
  if (form && window.fetch) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearErrors();

      const payload = {};
      for (const id of inputIds) {
        const el = document.getElementById(id);
        payload[id] = el ? el.value.trim() : "";
      }

      if (predictBtn) {
        predictBtn.disabled = true;
        predictBtn.textContent = "Predicting...";
      }

      try {
        const response = await fetch("/api/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const contentType = response.headers.get("content-type") || "";
        if (!contentType.includes("application/json")) {
          showError([`Server returned an unexpected response (HTTP ${response.status}). Please try again.`]);
          return;
        }

        const data = await response.json();

        if (!response.ok) {
          const errs = Array.isArray(data.details) && data.details.length > 0
            ? data.details
            : [data.message || "Unable to generate prediction."];
          showError(errs);
          return;
        }

        renderPredictionResult(data);
      } catch (_err) {
        // Fallback to standard HTML form submission if fetch fails unexpectedly
        form.submit();
      } finally {
        if (predictBtn) {
          predictBtn.disabled = false;
          predictBtn.textContent = "Predict Species";
        }
      }
    });
  }

  function renderPredictionResult(data) {
    if (!contentBox) return;

    const imageMap = {
      setosa: "/static/images/iris_setosa.jpg",
      versicolor: "/static/images/iris_versicolor.jpg",
      virginica: "/static/images/iris_virginica.jpg",
    };

    const speciesDisplayMap = {
      setosa: "Iris Setosa",
      versicolor: "Iris Versicolor",
      virginica: "Iris Virginica",
    };

    const imgSrc = imageMap[data.species_key] || imageMap.setosa;
    let probHtml = "";
    if (data.probabilities) {
      const rows = Object.entries(data.probabilities)
        .map(([key, prob]) => {
          const pct = (Number(prob) * 100).toFixed(2);
          const label = speciesDisplayMap[key] || key;
          const fillClass = key === data.species_key ? "prob-fill prob-fill-top" : "prob-fill";
          return `
            <div class="prob-row">
              <div class="prob-meta">
                <span>${escapeHtml(label)}</span>
                <span class="mono">${pct}%</span>
              </div>
              <div class="prob-track" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100">
                <div class="${fillClass}" style="width: ${pct}%;"></div>
              </div>
            </div>
          `;
        })
        .join("");

      probHtml = `<div class="prob-section"><h4>Class Probability Distribution</h4>${rows}</div>`;
    }

    const m = data.submitted_measurements || {};
    contentBox.innerHTML = `
      <div class="result-image-wrap">
        <img src="${imgSrc}" alt="${escapeHtml(data.predicted_species)}" />
      </div>
      <p class="result-kicker">Classification Result</p>
      <h3 class="result-species">${escapeHtml(data.predicted_species)}</h3>
      <p class="result-message">${escapeHtml(data.message)}</p>
      ${probHtml}
      <div class="submitted-box">
        <h4>Submitted Measurements</h4>
        <dl class="submitted-grid">
          <div><dt>Sepal Length</dt><dd class="mono">${escapeHtml(String(m.sepal_length))} cm</dd></div>
          <div><dt>Sepal Width</dt><dd class="mono">${escapeHtml(String(m.sepal_width))} cm</dd></div>
          <div><dt>Petal Length</dt><dd class="mono">${escapeHtml(String(m.petal_length))} cm</dd></div>
          <div><dt>Petal Width</dt><dd class="mono">${escapeHtml(String(m.petal_width))} cm</dd></div>
        </dl>
      </div>
    `;

    if (emptyBox) emptyBox.classList.add("hidden");
    contentBox.classList.remove("hidden");
  }
});
