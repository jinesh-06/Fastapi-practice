(() => {
  const SESSION_STORAGE_KEY = "student_chat_session_id";

  const chatMessages = document.getElementById("chat-messages");
  const emptyState = document.getElementById("empty-state");
  const chatForm = document.getElementById("chat-form");
  const messageInput = document.getElementById("message-input");
  const sendButton = document.getElementById("send-button");
  const loadingIndicator = document.getElementById("loading-indicator");
  const errorBanner = document.getElementById("error-banner");
  const sessionBadge = document.getElementById("session-badge");
  const newSessionBtn = document.getElementById("new-session-btn");
  const starterButtons = document.querySelectorAll(".starter-btn");

  let isSubmitting = false;
  let sessionId = getOrCreateSessionId();

  function createSessionId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return `session_${window.crypto.randomUUID().slice(0, 8)}`;
    }
    return `session_${Date.now().toString(36)}`;
  }

  function getOrCreateSessionId() {
    const existing = window.localStorage.getItem(SESSION_STORAGE_KEY);
    if (existing && existing.trim()) {
      return existing.trim();
    }
    const created = createSessionId();
    window.localStorage.setItem(SESSION_STORAGE_KEY, created);
    return created;
  }

  function updateSessionBadge() {
    sessionBadge.textContent = `Session: ${sessionId}`;
  }

  function showError(message) {
    errorBanner.textContent = message;
    errorBanner.hidden = false;
  }

  function clearError() {
    errorBanner.textContent = "";
    errorBanner.hidden = true;
  }

  function setLoading(loading, label = "Waiting for response...") {
    isSubmitting = loading;
    sendButton.disabled = loading;
    loadingIndicator.hidden = !loading;
    const textNode = loadingIndicator.querySelector(".loading-text");
    if (textNode) {
      textNode.textContent = label;
    }
  }

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function hideEmptyState() {
    if (emptyState) {
      emptyState.hidden = true;
    }
  }

  function formatFallbackReason(reason) {
    const labels = {
      missing_api_key: "Fallback (no API key)",
      rate_limit: "Fallback (quota limit)",
      network_error: "Fallback (network error)",
      provider_error: "Fallback (provider error)",
    };
    return labels[reason] || "Fallback";
  }

  function appendMessage(role, text, providerInfo = null) {
    hideEmptyState();

    const row = document.createElement("div");
    row.className = `message-row ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = text;
    row.appendChild(bubble);

    const meta = document.createElement("div");
    meta.className = "message-meta";

    const label = document.createElement("span");
    label.textContent = role === "user" ? "You" : "Assistant";
    meta.appendChild(label);

    if (role === "assistant" && providerInfo && providerInfo.provider) {
      const badge = document.createElement("span");
      const isGemini = providerInfo.provider === "gemini";
      badge.className = `provider-badge ${isGemini ? "gemini" : "fallback"}`;
      badge.textContent = isGemini
        ? "Gemini"
        : formatFallbackReason(providerInfo.reason);
      meta.appendChild(badge);
    }

    row.appendChild(meta);
    chatMessages.appendChild(row);
    scrollToBottom();

    return { row, bubble, meta };
  }

  function setAssistantProviderBadge(metaElement, provider, reason) {
    const existingBadge = metaElement.querySelector(".provider-badge");
    if (existingBadge) {
      existingBadge.remove();
    }

    const badge = document.createElement("span");
    const isGemini = provider === "gemini";
    badge.className = `provider-badge ${isGemini ? "gemini" : "fallback"}`;
    badge.textContent = isGemini ? "Gemini" : formatFallbackReason(reason);
    metaElement.appendChild(badge);
  }

  function autoResizeInput() {
    messageInput.style.height = "auto";
    messageInput.style.height = `${Math.min(messageInput.scrollHeight, 150)}px`;
  }

  async function loadExistingSessionMessages() {
    try {
      const response = await fetch("/messages");
      if (!response.ok) {
        return;
      }
      const messages = await response.json();
      const sessionMessages = messages.filter(
        (item) => item.session_id === sessionId
      );
      if (sessionMessages.length === 0) {
        return;
      }

      sessionMessages.forEach((item) => {
        const role =
          item.role === "assistant" || item.sender === "assistant"
            ? "assistant"
            : "user";
        appendMessage(role, item.message);
      });
    } catch {
      // Do not block chat if loading previous messages fails.
    }
  }

  async function sendStreamingMessage(text) {
    if (isSubmitting) {
      return;
    }

    const trimmed = text.trim();
    if (!trimmed) {
      showError("Please enter a message before sending.");
      return;
    }

    clearError();
    appendMessage("user", trimmed);
    messageInput.value = "";
    autoResizeInput();

    setLoading(true, "Connecting...");

    let assistantEntry = null;

    try {
      const response = await fetch("/chat/stream", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          session_id: sessionId,
          message: trimmed,
        }),
      });

      if (!response.ok) {
        let errorMessage = `Request failed with status ${response.status}.`;
        try {
          const payload = await response.json();
          if (payload && payload.detail) {
            errorMessage =
              typeof payload.detail === "string"
                ? payload.detail
                : "Please check your message and try again.";
          }
        } catch {
          // Ignore non-JSON error bodies.
        }
        throw new Error(errorMessage);
      }

      if (!response.body) {
        throw new Error("Streaming is not supported by this browser.");
      }

      const provider = response.headers.get("X-Chat-Provider") || "gemini";
      const fallbackReason = response.headers.get("X-Fallback-Reason");

      assistantEntry = appendMessage("assistant", "");
      setAssistantProviderBadge(assistantEntry.meta, provider, fallbackReason);
      setLoading(true, "Streaming response...");

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");

      while (true) {
        const { value, done } = await reader.read();
        if (done) {
          const remaining = decoder.decode();
          if (remaining) {
            assistantEntry.bubble.textContent += remaining;
            scrollToBottom();
          }
          break;
        }

        const chunkText = decoder.decode(value, { stream: true });
        if (chunkText) {
          assistantEntry.bubble.textContent += chunkText;
          scrollToBottom();
        }
      }

      if (!assistantEntry.bubble.textContent.trim()) {
        assistantEntry.bubble.textContent = "No response was received.";
      }
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Unable to send your message right now.";
      showError(message);
      if (assistantEntry && !assistantEntry.bubble.textContent.trim()) {
        assistantEntry.row.remove();
      }
    } finally {
      setLoading(false);
      messageInput.focus();
    }
  }

  chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    sendStreamingMessage(messageInput.value);
  });

  messageInput.addEventListener("input", autoResizeInput);

  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendStreamingMessage(messageInput.value);
    }
  });

  starterButtons.forEach((button) => {
    button.addEventListener("click", () => {
      const prompt = button.getAttribute("data-prompt") || "";
      if (prompt) {
        sendStreamingMessage(prompt);
      }
    });
  });

  newSessionBtn.addEventListener("click", () => {
    if (isSubmitting) {
      return;
    }
    sessionId = createSessionId();
    window.localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
    updateSessionBadge();
    clearError();

    chatMessages.querySelectorAll(".message-row").forEach((row) => row.remove());
    if (emptyState) {
      emptyState.hidden = false;
    }
    messageInput.focus();
  });

  updateSessionBadge();
  loadExistingSessionMessages();
})();
