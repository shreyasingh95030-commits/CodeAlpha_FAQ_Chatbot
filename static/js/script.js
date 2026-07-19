(function () {
  "use strict";

  const chatWindow = document.getElementById("chat-window");
  const suggestionsRow = document.getElementById("suggestions-row");
  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-input");
  const sendButton = document.getElementById("send-button");

  const GREETING =
    "Hi! I'm ShopBot, your store assistant. Ask me about orders, shipping, returns, payments, or your account.";

  function formatTime(date) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function scrollToBottom() {
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  function appendMessage(text, sender, options) {
    options = options || {};
    const message = document.createElement("div");
    message.className = "message " + sender + (options.fallback ? " fallback" : "");

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;

    const timestamp = document.createElement("div");
    timestamp.className = "timestamp";
    timestamp.textContent = formatTime(new Date());

    message.appendChild(bubble);
    message.appendChild(timestamp);
    chatWindow.appendChild(message);
    scrollToBottom();
    return message;
  }

  function showTypingIndicator() {
    const indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.id = "typing-indicator";
    indicator.innerHTML = "<span></span><span></span><span></span>";
    chatWindow.appendChild(indicator);
    scrollToBottom();
  }

  function removeTypingIndicator() {
    const indicator = document.getElementById("typing-indicator");
    if (indicator) {
      indicator.remove();
    }
  }

  function renderSuggestions(questions) {
    suggestionsRow.innerHTML = "";
    (questions || []).forEach(function (question) {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "suggestion-chip";
      chip.textContent = question;
      chip.addEventListener("click", function () {
        sendMessage(question);
      });
      suggestionsRow.appendChild(chip);
    });
  }

  function setInputEnabled(enabled) {
    chatInput.disabled = !enabled;
    sendButton.disabled = !enabled;
    if (enabled) {
      chatInput.focus();
    }
  }

  async function sendMessage(text) {
    const trimmed = text.trim();
    if (!trimmed) {
      return;
    }

    appendMessage(trimmed, "user");
    renderSuggestions([]);
    setInputEnabled(false);
    showTypingIndicator();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
      });

      removeTypingIndicator();

      if (!response.ok) {
        appendMessage("Something went wrong on the server. Please try again.", "bot", { fallback: true });
        return;
      }

      const data = await response.json();
      appendMessage(data.answer, "bot", { fallback: data.is_fallback });

      if (data.is_fallback && data.suggestions && data.suggestions.length) {
        renderSuggestions(data.suggestions);
      }
    } catch (error) {
      removeTypingIndicator();
      appendMessage("I couldn't reach the server. Check your connection and try again.", "bot", {
        fallback: true,
      });
    } finally {
      setInputEnabled(true);
    }
  }

  chatForm.addEventListener("submit", function (event) {
    event.preventDefault();
    const text = chatInput.value;
    chatInput.value = "";
    sendMessage(text);
  });

  async function init() {
    appendMessage(GREETING, "bot");
    try {
      const response = await fetch("/api/starter-questions");
      if (response.ok) {
        const data = await response.json();
        renderSuggestions(data.questions);
      }
    } catch (error) {
      // Starter chips are a nice-to-have; silently skip if unavailable.
    }
    chatInput.focus();
  }

  init();
})();
