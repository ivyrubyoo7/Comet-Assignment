/* ==========================================================================
   Aster & Row — Customer Support Script
   Vanilla JS: chat handling, backend calls, theme toggle, mobile nav.
   ========================================================================== */

(function () {
  "use strict";

  /* ------------------------------------------------------------------ */
  /* Element references                                                  */
  /* ------------------------------------------------------------------ */

  const chatLog = document.getElementById("chat-log");
  const chatEmptyState = document.getElementById("chat-empty-state");
  const chatLoadingIndicator = document.getElementById("chat-loading-indicator");
  const chatLiveRegion = document.getElementById("chat-live-region");

  const chatForm = document.getElementById("chat-input-form");
  const chatInput = document.getElementById("chat-input");
  const chatSendBtn = document.getElementById("chat-send-btn");
  const newConversationBtn = document.getElementById("chat-new-conversation-btn");

  const quickQuestionButtons = document.querySelectorAll(".quick-question-btn");

  const themeToggle = document.getElementById("theme-toggle");
  const mobileNavToggle = document.getElementById("mobile-nav-toggle");
  const mainNav = document.getElementById("main-nav");

  const QUICK_QUESTIONS = {
    "order-status": "Where is my order?",
    "return-policy": "What's your return policy?",
    "shipping-canada": "Do you ship to Canada?",
    "warranty-info": "What is your warranty policy?",
  };

  const INITIAL_GREETING =
    "Hi, welcome to Aster & Row support. What can I help you with today?";

  /* ------------------------------------------------------------------ */
  /* Backend communication                                               */
  /* ------------------------------------------------------------------ */

  /**
   * Sends a user message to the backend and returns the agent's reply.
   * Easy to modify later if the endpoint or payload shape changes.
   * @param {string} message
   * @returns {Promise<string>} agent response text
   */
  async function sendMessageToBackend(message) {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message }),
    });

    if (!res.ok) {
      throw new Error("Chat request failed with status " + res.status);
    }

    const data = await res.json();

    if (!data || typeof data.response !== "string") {
      throw new Error("Malformed response from chat API");
    }

    return data.response;
  }

  /**
   * Tells the backend to reset the conversation.
   * @returns {Promise<void>}
   */
  async function resetConversationOnBackend() {
    const res = await fetch("/api/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });

    if (!res.ok) {
      throw new Error("Reset request failed with status " + res.status);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Chat log rendering                                                  */
  /* ------------------------------------------------------------------ */

  function updateEmptyState() {
    const hasMessages = chatLog.querySelector(".chat-message") !== null;
    chatEmptyState.hidden = hasMessages;
  }

  function scrollChatToBottom() {
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  /**
   * Appends a message bubble to the chat log.
   * @param {"agent"|"user"} role
   * @param {string} text
   */

function renderMarkdown(text) {
  if (!text) {
    return "";
  }

  const escaped = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  const lines = escaped.split("\n");

  let html = "";
  let inList = false;
  let inTable = false;
  let tableRows = [];

  function closeList() {
    if (inList) {
      html += "</ul>";
      inList = false;
    }
  }

  function renderTable() {
    if (tableRows.length < 2) {
      return;
    }

    const headers = tableRows[0];
    const rows = tableRows.slice(2);

    html += '<div class="markdown-table-wrapper">';
    html += "<table>";
    html += "<thead><tr>";

    headers.forEach((cell) => {
      html += `<th>${formatInlineMarkdown(cell)}</th>`;
    });

    html += "</tr></thead>";
    html += "<tbody>";

    rows.forEach((row) => {
      html += "<tr>";

      row.forEach((cell) => {
        html += `<td>${formatInlineMarkdown(cell)}</td>`;
      });

      html += "</tr>";
    });

    html += "</tbody>";
    html += "</table>";
    html += "</div>";

    tableRows = [];
    inTable = false;
  }

  for (const rawLine of lines) {
    const trimmed = rawLine.trim();

    if (!trimmed) {
      closeList();

      if (inTable) {
        renderTable();
      }

      continue;
    }

    /* Markdown table */
    if (trimmed.startsWith("|") && trimmed.endsWith("|")) {
      closeList();

      const cells = trimmed
        .slice(1, -1)
        .split("|")
        .map((cell) => cell.trim());

      /* Ignore separator row: |---|---| */
      const isSeparator = cells.every((cell) =>
        /^:?-+:?$/.test(cell)
      );

      if (isSeparator) {
        inTable = true;
        continue;
      }

      if (!inTable && tableRows.length === 0) {
        inTable = true;
      }

      tableRows.push(cells);
      continue;
    }

    if (inTable) {
      renderTable();
    }

    /* Bullet list */
    if (/^[-*]\s+/.test(trimmed)) {
      if (!inList) {
        html += "<ul>";
        inList = true;
      }

      const item = trimmed.replace(/^[-*]\s+/, "");

      html += `<li>${formatInlineMarkdown(item)}</li>`;
      continue;
    }

    closeList();
    /* Section labels ending with a dash */
      if (/^[A-Za-z][A-Za-z\s'&]+[–-]\s*$/.test(trimmed)) {
        html += `<h4>${formatInlineMarkdown(
          trimmed.replace(/[–-]\s*$/, "")
        )}</h4>`;
        continue;
      }
    /* Headings */
    if (/^###\s+/.test(trimmed)) {
      html += `<h4>${formatInlineMarkdown(
        trimmed.replace(/^###\s+/, "")
      )}</h4>`;
      continue;
    }

    if (/^##\s+/.test(trimmed)) {
      html += `<h3>${formatInlineMarkdown(
        trimmed.replace(/^##\s+/, "")
      )}</h3>`;
      continue;
    }

    if (/^#\s+/.test(trimmed)) {
      html += `<h2>${formatInlineMarkdown(
        trimmed.replace(/^#\s+/, "")
      )}</h2>`;
      continue;
    }

    /* Normal paragraph */
    html += `<p>${formatInlineMarkdown(trimmed)}</p>`;
  }

  closeList();

  if (inTable) {
    renderTable();
  }

  return html;
}


function formatInlineMarkdown(text) {
  return text
    .replace(/&lt;br\s*\/?&gt;/gi, "<br>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>");
}

  function appendMessage(role, text) {
    const article = document.createElement("article");
    article.className = "chat-message chat-message--" + role;
    article.setAttribute(
      "aria-label",
      role === "agent" ? "Support agent message" : "Your message"
    );

    const author = document.createElement("p");
    author.className = "chat-message-author";
    author.textContent = role === "agent" ? "Support Agent" : "You";

    const body = document.createElement("p");
    body.className = "chat-message-text";
    body.innerHTML = renderMarkdown(text);

    article.appendChild(author);
    article.appendChild(body);
    chatLog.appendChild(article);

    updateEmptyState();
    scrollChatToBottom();

    return article;
  }

  function announceToLiveRegion(text) {
    chatLiveRegion.textContent = text;
  }

  function clearChatLog() {
    chatLog.innerHTML = "";
  }

  /* ------------------------------------------------------------------ */
  /* Loading / disabled state                                           */
  /* ------------------------------------------------------------------ */

  function setLoadingState(isLoading) {
    chatLoadingIndicator.hidden = !isLoading;
    chatSendBtn.disabled = isLoading;
    chatInput.disabled = isLoading;
  }

  /* ------------------------------------------------------------------ */
  /* Sending a message (shared by form submit + quick questions)         */
  /* ------------------------------------------------------------------ */

  async function submitMessage(rawMessage) {
    const message = rawMessage.trim();

    if (!message) {
      return;
    }

    appendMessage("user", message);
    chatInput.value = "";
    resetTextareaHeight();

    setLoadingState(true);

    try {
      const reply = await sendMessageToBackend(message);
      appendMessage("agent", reply);
      announceToLiveRegion("Support agent: " + reply);
    } catch (err) {
      const fallback =
        "Sorry, something went wrong while sending your message. Please try again.";
      appendMessage("agent", fallback);
      announceToLiveRegion(fallback);
    } finally {
      setLoadingState(false);
      chatInput.focus();
    }
  }

  function resetTextareaHeight() {
    chatInput.style.height = "";
  }

  /* ------------------------------------------------------------------ */
  /* Chat form submission                                                */
  /* ------------------------------------------------------------------ */

  function handleChatFormSubmit(event) {
    event.preventDefault();
    submitMessage(chatInput.value);
  }

  function handleChatInputKeydown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      submitMessage(chatInput.value);
    }
    // Shift+Enter: allow default behavior (newline), do not submit.
  }

  /* ------------------------------------------------------------------ */
  /* Quick questions                                                    */
  /* ------------------------------------------------------------------ */

  function handleQuickQuestionClick(event) {
    const button = event.currentTarget;
    const key = button.getAttribute("data-question");
    const question = QUICK_QUESTIONS[key];

    if (!question) {
      return;
    }

    chatInput.value = question;
    submitMessage(question);
  }

  /* ------------------------------------------------------------------ */
  /* New conversation                                                    */
  /* ------------------------------------------------------------------ */

  async function handleNewConversation() {
    newConversationBtn.disabled = true;

    try {
      await resetConversationOnBackend();
    } catch (err) {
      // Reset the UI regardless, but let the user know the backend call failed.
      announceToLiveRegion(
        "Could not reset the conversation on the server. Starting a new local conversation."
      );
    } finally {
      clearChatLog();
      appendMessage("agent", INITIAL_GREETING);
      announceToLiveRegion(INITIAL_GREETING);
      newConversationBtn.disabled = false;
      chatInput.focus();
    }
  }

  /* ------------------------------------------------------------------ */
  /* Theme toggle                                                        */
  /* ------------------------------------------------------------------ */

  const THEME_STORAGE_KEY = "aster-row-theme";

  function getPreferredTheme() {
    const saved = localStorage.getItem(THEME_STORAGE_KEY);
    if (saved === "dark" || saved === "light") {
      return saved;
    }

    const prefersDark = window.matchMedia(
      "(prefers-color-scheme: dark)"
    ).matches;
    return prefersDark ? "dark" : "light";
  }

  function applyTheme(theme) {
    if (theme === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
    } else {
      document.documentElement.removeAttribute("data-theme");
    }
    themeToggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
  }

  function initTheme() {
    applyTheme(getPreferredTheme());
  }

  function handleThemeToggleClick() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    const nextTheme = isDark ? "light" : "dark";
    applyTheme(nextTheme);
    localStorage.setItem(THEME_STORAGE_KEY, nextTheme);
  }

  /* ------------------------------------------------------------------ */
  /* Mobile navigation                                                   */
  /* ------------------------------------------------------------------ */

  function handleMobileNavToggleClick() {
    const isOpen = mainNav.classList.toggle("is-open");
    mobileNavToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
    mobileNavToggle.setAttribute(
      "aria-label",
      isOpen ? "Close navigation menu" : "Open navigation menu"
    );
  }

  /* ------------------------------------------------------------------ */
  /* Init                                                                */
  /* ------------------------------------------------------------------ */

  function init() {
    initTheme();
    updateEmptyState();

    chatForm.addEventListener("submit", handleChatFormSubmit);
    chatInput.addEventListener("keydown", handleChatInputKeydown);

    quickQuestionButtons.forEach((button) => {
      button.addEventListener("click", handleQuickQuestionClick);
    });

    newConversationBtn.addEventListener("click", handleNewConversation);

    themeToggle.addEventListener("click", handleThemeToggleClick);
    mobileNavToggle.addEventListener("click", handleMobileNavToggleClick);
  }

  document.addEventListener("DOMContentLoaded", init);
})();