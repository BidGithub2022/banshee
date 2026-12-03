"use strict";

// Results echo user text, so everything is rendered with textContent only.
const STAGE_LABELS = {
  impersonation: "Pretending to be a trusted organization",
  urgency: "Pressure to act quickly",
  payment: "Request for money or payment",
  reputation: "Matches a reported scam",
};

function bandFor(score) {
  if (score <= 0) return "No common signs found";
  if (score <= 3) return "Weak signs";
  if (score <= 6) return "Some signs";
  return "Several signs";
}

const form = document.getElementById("check-form");
const input = document.getElementById("message");
const senderInput = document.getElementById("sender");
const button = document.getElementById("check-button");
const errorBox = document.getElementById("error");
const resultBox = document.getElementById("result");

function showError(text) {
  resultBox.hidden = true;
  errorBox.textContent = text;
  errorBox.hidden = false;
}

function showResult(data) {
  errorBox.hidden = true;
  document.getElementById("score-text").textContent = "Score " + data.score + " of 10.";
  document.getElementById("band").textContent = bandFor(data.score);
  document.getElementById("score-bar").value = data.score;
  // Styling hook only. The score and band label carry the meaning.
  resultBox.dataset.level = data.score >= 7 ? "high" : data.score >= 4 ? "mid" : "low";
  document.getElementById("reason").textContent = data.reason;

  const list = document.getElementById("signals");
  list.replaceChildren();
  if (data.signals.length === 0) {
    const item = document.createElement("li");
    item.textContent = "None";
    list.appendChild(item);
  }
  for (const signal of data.signals) {
    const item = document.createElement("li");
    const label = document.createElement("strong");
    label.textContent = STAGE_LABELS[signal.stage] || signal.stage;
    item.appendChild(label);
    item.appendChild(document.createTextNode(': "' + signal.matched_text + '"'));
    list.appendChild(item);
  }
  resultBox.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  button.disabled = true;
  try {
    const response = await fetch("/api/score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: input.value, sender: senderInput.value.trim() || null }),
    });
    const data = await response.json();
    if (response.ok) {
      showResult(data);
    } else {
      showError(data.error || "Something went wrong. Please try again.");
    }
  } catch (err) {
    showError("Could not reach the server. Please try again.");
  } finally {
    button.disabled = false;
  }
});
