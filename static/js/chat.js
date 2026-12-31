/**
 * Frontend chat logic for CampusAssist — College FAQ Chatbot.
 * Handles welcome message, sending questions to the Flask backend,
 * rendering bubbles with timestamps, empty input validation, and clear chat.
 */

const chatMessages = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const clearChatBtn = document.getElementById("clear-chat-btn");
const suggestionsBar = document.getElementById("suggestions-bar");
const inputError = document.getElementById("input-error");

// Reusable inline SVG chatbot icon for bot message avatars
const BOT_ICON_SVG = `
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d="M12 2v4" />
    <rect x="4" y="6" width="16" height="12" rx="4" />
    <circle cx="9.5" cy="12" r="1.2" fill="currentColor" stroke="none" />
    <circle cx="14.5" cy="12" r="1.2" fill="currentColor" stroke="none" />
    <path d="M9 15.5c.8.6 1.9 1 3 1s2.2-.4 3-1" />
  </svg>
`;

/** Return the current time formatted like "07:15 PM". */
function getFormattedTime() {
  return new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

/** Show or hide the inline validation error message. */
function showError(message) {
  inputError.textContent = message;
  inputError.hidden = false;
}

function hideError() {
  inputError.hidden = true;
  inputError.textContent = "";
}

/** Scroll the chat history cleanly to the newest message. */
function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Append a message bubble to the chat window.
 * @param {string} sender - "user" or "bot"
 * @param {string} text - Message text content
 * @param {object} [meta] - Optional metadata (timestamp, category, similarity, matchedQuestion)
 */
function addMessage(sender, text, meta = {}) {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;

  // Add avatar icon for bot responses on the left
  if (sender === "bot") {
    const avatar = document.createElement("div");
    avatar.className = "bot-avatar msg-avatar";
    avatar.innerHTML = BOT_ICON_SVG;
    row.appendChild(avatar);
  }

  const content = document.createElement("div");
  content.className = "message-content";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const textNode = document.createElement("p");
  textNode.textContent = text;
  bubble.appendChild(textNode);

  // If the backend matched an FAQ, display the matched question subtly below the answer
  if (sender === "bot" && meta.matchedQuestion) {
    const ref = document.createElement("div");
    ref.className = "matched-question";
    const label = document.createElement("strong");
    label.textContent = "Matched FAQ: ";
    ref.appendChild(label);
    ref.appendChild(document.createTextNode(meta.matchedQuestion));
    bubble.appendChild(ref);
  }

  content.appendChild(bubble);

  // Timestamp & optional match badge
  const metaRow = document.createElement("div");
  metaRow.className = "message-meta";

  if (sender === "bot" && meta.category) {
    const badge = document.createElement("span");
    badge.className = "match-badge";
    const percent =
      typeof meta.similarity === "number"
        ? ` · ${Math.round(meta.similarity * 100)}% match`
        : "";
    badge.textContent = `${meta.category}${percent}`;
    metaRow.appendChild(badge);
  }

  const time = document.createElement("span");
  time.textContent = meta.timestamp || getFormattedTime();
  metaRow.appendChild(time);

  content.appendChild(metaRow);
  row.appendChild(content);
  chatMessages.appendChild(row);
  scrollToBottom();
}

/** Display a temporary typing indicator while waiting for the backend response. */
function showTypingIndicator() {
  const row = document.createElement("div");
  row.className = "message-row bot";
  row.id = "typing-indicator";

  const avatar = document.createElement("div");
  avatar.className = "bot-avatar msg-avatar";
  avatar.innerHTML = BOT_ICON_SVG;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = `<div class="typing-dots" aria-label="Bot is typing"><span></span><span></span><span></span></div>`;

  row.appendChild(avatar);
  row.appendChild(bubble);
  chatMessages.appendChild(row);
  scrollToBottom();
}

function removeTypingIndicator() {
  const indicator = document.getElementById("typing-indicator");
  if (indicator) {
    indicator.remove();
  }
}

/** Show the initial welcome message whenever the page opens or chat is cleared. */
function showWelcomeMessage() {
  addMessage(
    "bot",
    "Hello! Welcome to CampusAssist. I can answer questions about admissions, courses, fees, examinations, attendance, library, hostel, placements, scholarships, and contact details. How can I help you today?",
    { timestamp: getFormattedTime() }
  );
}

/** Send a user question to the Flask /api/chat endpoint and display the reply. */
async function sendMessage(rawQuestion) {
  const question = rawQuestion.trim();

  // Client-side check for empty or whitespace-only input
  if (!question) {
    showError("Please type a question before sending.");
    userInput.focus();
    return;
  }

  hideError();
  addMessage("user", question, { timestamp: getFormattedTime() });
  userInput.value = "";
  userInput.disabled = true;
  sendBtn.disabled = true;
  showTypingIndicator();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: question }),
    });

    const data = await response.json();
    removeTypingIndicator();

    if (!response.ok) {
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }

    addMessage("bot", data.answer, {
      timestamp: data.timestamp,
      category: data.matched ? data.category : null,
      similarity: data.matched ? data.similarity : null,
      matchedQuestion: data.matched ? data.matched_question : null,
    });
  } catch (error) {
    removeTypingIndicator();
    addMessage(
      "bot",
      "Unable to reach the server right now. Please make sure the Flask backend is running.",
      { timestamp: getFormattedTime() }
    );
  } finally {
    userInput.disabled = false;
    sendBtn.disabled = false;
    userInput.focus();
  }
}

/** Load quick-suggestion chips from the backend API. */
async function loadSuggestions() {
  try {
    const response = await fetch("/api/faqs");
    if (!response.ok) return;
    const data = await response.json();

    suggestionsBar.innerHTML = "";
    (data.suggestions || []).forEach((question) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "suggestion-chip";
      chip.textContent = question;
      chip.addEventListener("click", () => {
        sendMessage(question);
      });
      suggestionsBar.appendChild(chip);
    });
  } catch (error) {
    // Suggestions are optional; fail silently if unavailable
  }
}

// Form submission handler (supports Enter key and Send button)
chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(userInput.value);
});

// Clear validation banner as soon as the user types again
userInput.addEventListener("input", () => {
  if (!inputError.hidden && userInput.value.trim()) {
    hideError();
  }
});

// Clear Chat button handler
clearChatBtn.addEventListener("click", () => {
  chatMessages.innerHTML = "";
  hideError();
  showWelcomeMessage();
  userInput.focus();
});

// Initialize chatbot on page load
showWelcomeMessage();
loadSuggestions();
userInput.focus();
