const API_BASE_URL = "http://localhost:8000";
const CATEGORIES = [
  "Billing & Payments",
  "Account & Security",
  "Technical Issue",
  "Orders & Shipping"
];
const STATUSES = ["Open", "In Progress", "Resolved"];
const app = document.querySelector("#app");

const state = {
  view: "auth",
  authMode: "login",
  user: null,
  tickets: [],
  ticket: null,
  filter: "All",
  search: "",
  category: "All categories",
  loading: false,
  notice: "",
  noticeType: "error",
  connection: "unknown"
};

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "\"": "&quot;",
    "'": "&#39;"
  })[character]);
}

function normalizeStatus(status) {
  const value = String(status ?? "Open").trim().toLowerCase().replace(/[_-]+/g, " ");
  if (value === "in progress" || value === "inprogress") return "In Progress";
  if (value === "resolved" || value === "closed") return "Resolved";
  return "Open";
}

function statusClass(status) {
  return `status-${normalizeStatus(status).toLowerCase().replace(/\s+/g, "-")}`;
}

function statusBadge(status) {
  const normalized = normalizeStatus(status);
  return `<span class="status-badge ${statusClass(normalized)}">${escapeHtml(normalized)}</span>`;
}

function formatDate(value, options = {}) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return escapeHtml(value);
  return new Intl.DateTimeFormat(undefined, options).format(date);
}

function formatDateTime(value) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return escapeHtml(value);
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit"
  }).format(date);
}

function ticketId(ticket) {
  return ticket.id ?? ticket.ticket_id ?? "";
}

function ticketMessages(ticket) {
  return Array.isArray(ticket.messages)
    ? ticket.messages
    : Array.isArray(ticket.ticket_messages)
      ? ticket.ticket_messages
      : [];
}

function ticketCategory(ticket) {
  return ticket.category?.name ?? ticket.category_name ?? ticket.category ?? "General";
}

function ticketStatus(ticket) {
  return normalizeStatus(ticket.status);
}

function noticeMarkup() {
  if (!state.notice) return "";
  const type = state.noticeType === "success" ? " success" : "";
  return `<div class="notice${type}" role="alert">${escapeHtml(state.notice)}</div>`;
}

function brandMarkup() {
  return `<a class="brand" href="#" data-action="home" aria-label="GloopDesk home">
    <span class="brand-mark" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4.5 12V10a7.5 7.5 0 0 1 15 0v2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <rect x="3.5" y="11" width="4" height="6" rx="2" fill="currentColor"/>
        <rect x="16.5" y="11" width="4" height="6" rx="2" fill="currentColor"/>
        <path d="M18.5 17v.5a3 3 0 0 1-3 3H13" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <circle cx="11" cy="20.5" r="1.5" fill="currentColor"/>
      </svg>
    </span><span class="brand-name"><span>Gloop</span><span class="brand-name-light">Desk</span></span>
  </a>`;
}

function headerMarkup() {
  const displayName = state.user?.name || state.user?.full_name || state.user?.email || "My account";
  const firstLetter = displayName.trim().charAt(0).toUpperCase() || "U";
  const activeTickets = state.view === "dashboard" || state.view === "detail";
  return `<header class="topbar">
    <div class="topbar-inner">
      ${brandMarkup()}
      <nav class="main-nav" aria-label="Main navigation">
        <button class="nav-link${activeTickets ? " is-active" : ""}" type="button" data-action="dashboard">My tickets</button>
        <button class="nav-link${state.view === "create" ? " is-active" : ""}" type="button" data-action="create">Submit request</button>
      </nav>
      <span class="topbar-spacer"></span>
      <span class="user-chip"><span class="avatar">${escapeHtml(firstLetter)}</span>${escapeHtml(displayName)}</span>
      ${state.view === "detail"
        ? `<button class="button button-small" type="button" data-action="create"><span aria-hidden="true">＋</span> Open a ticket</button>`
        : ""}
    </div>
  </header>`;
}

function footerMarkup() {
  let connectionText = "FastAPI · localhost:8000";
  if (state.connection === "connected") connectionText = "Connected to FastAPI backend";
  if (state.connection === "disconnected") connectionText = "Backend unavailable — check FastAPI";
  const dotClass = state.connection === "connected"
    ? " connected"
    : state.connection === "disconnected"
      ? " disconnected"
      : "";
  return `<footer class="footer"><div class="footer-inner">
    <span>GloopDesk Customer Support</span>
    <span class="footer-status"><span class="connection-dot${dotClass}"></span>${escapeHtml(connectionText)}</span>
  </div></footer>`;
}

function shell(content) {
  app.innerHTML = `${headerMarkup()}<section class="page">${noticeMarkup()}${content}</section>${footerMarkup()}`;
}

function authPage() {
  app.innerHTML = `<header class="auth-topbar"><div class="auth-topbar-inner">
    ${brandMarkup()}
    <button class="back-link" type="button" data-action="dashboard"><span aria-hidden="true">←</span> Back to tickets</button>
  </div></header>
  <section class="auth-page">
    ${noticeMarkup()}
    <div class="auth-card">
      <h1>${state.authMode === "login" ? "Welcome back" : "Create your account"}</h1>
      <p>${state.authMode === "login" ? "Sign in to submit support requests and track replies." : "Create an account to submit and track support requests."}</p>
      <div class="auth-tabs" role="tablist" aria-label="Account options">
        <button class="auth-tab${state.authMode === "login" ? " is-active" : ""}" type="button" data-action="auth-login" role="tab" aria-selected="${state.authMode === "login"}">Sign in</button>
        <button class="auth-tab${state.authMode === "register" ? " is-active" : ""}" type="button" data-action="auth-register" role="tab" aria-selected="${state.authMode === "register"}">Create account</button>
      </div>
      <form class="form-stack" data-form="auth">
        ${state.authMode === "register" ? `<div class="field">
          <label for="auth-name">Full name</label>
          <input class="control" id="auth-name" name="name" autocomplete="name" placeholder="Maya Lin" required>
        </div>` : ""}
        <div class="field">
          <label for="auth-email">Email address</label>
          <input class="control" id="auth-email" name="email" type="email" autocomplete="email" placeholder="maya@company.com" required>
        </div>
        <div class="field">
          <div class="password-label-row"><label for="auth-password">Password</label>
            ${state.authMode === "login" ? `<button class="text-button" type="button" data-action="forgot-password">Forgot password?</button>` : ""}
          </div>
          <div class="password-wrap">
            <input class="control" id="auth-password" name="password" type="password" autocomplete="${state.authMode === "login" ? "current-password" : "new-password"}" placeholder="Enter your password" required minlength="6">
            <button class="password-toggle" type="button" data-action="toggle-password" aria-label="Show password">Show</button>
          </div>
        </div>
        <button class="button auth-submit" type="submit" ${state.loading ? "disabled" : ""}>${state.loading ? "Please wait…" : state.authMode === "login" ? "Sign in to GloopDesk" : "Create account"}</button>
      </form>
    </div>
  </section>
  <footer class="footer"><div class="footer-inner"><span>GloopDesk Customer Support</span><span>FastAPI · localhost:8000</span></div></footer>`;
}

function filteredTickets() {
  const query = state.search.trim().toLowerCase();
  return state.tickets.filter((ticket) => {
    const status = ticketStatus(ticket);
    const statusMatch = state.filter === "All" || status === state.filter;
    const categoryMatch = state.category === "All categories" || ticketCategory(ticket) === state.category;
    const text = `${ticket.subject ?? ""} ${ticket.description ?? ""} ${ticketCategory(ticket)} ${ticketId(ticket)}`.toLowerCase();
    return statusMatch && categoryMatch && (!query || text.includes(query));
  });
}

function ticketCard(ticket) {
  const id = ticketId(ticket);
  const messageCount = ticketMessages(ticket).length;
  const updatedAt = ticket.updated_at ?? ticket.updatedAt ?? ticket.created_at;
  return `<a class="ticket-card" href="#ticket-${encodeURIComponent(id)}" data-action="open-ticket" data-ticket-id="${escapeHtml(id)}">
    <div class="ticket-meta">
      <span>${escapeHtml(id ? `LP-${String(id).replace(/^LP-/i, "")}` : "Ticket")} <span aria-hidden="true">/</span> <span class="ticket-category">${escapeHtml(ticketCategory(ticket))}</span></span>
      ${statusBadge(ticket.status)}
    </div>
    <h2>${escapeHtml(ticket.subject || "Untitled ticket")}</h2>
    <p>${escapeHtml(ticket.description || "No description provided.")}</p>
    <div class="ticket-bottom">
      <span class="message-count"><span aria-hidden="true">▢</span> ${messageCount} ${messageCount === 1 ? "message" : "messages"}</span>
      <span>Updated ${formatDate(updatedAt, { month: "short", day: "numeric", year: "numeric" })}</span>
    </div>
  </a>`;
}

function dashboardPage() {
  const openCount = state.tickets.filter((ticket) => ticketStatus(ticket) === "Open").length;
  const progressCount = state.tickets.filter((ticket) => ticketStatus(ticket) === "In Progress").length;
  const resolvedCount = state.tickets.filter((ticket) => ticketStatus(ticket) === "Resolved").length;
  const tickets = filteredTickets();
  const filters = ["All", "Open", "In Progress", "Resolved"];
  const content = `<div class="hero">
      <div><h1>Track your requests</h1><p>Submit a complaint, enquiry, or technical issue. Average first response is under 2 hours.</p></div>
      <div class="stats" aria-label="Ticket totals">
        <div class="stat-card"><span class="stat-label">Open</span><span class="stat-number">${openCount}</span></div>
        <div class="stat-card in-progress"><span class="stat-label">In progress</span><span class="stat-number">${progressCount}</span></div>
        <div class="stat-card resolved"><span class="stat-label">Resolved</span><span class="stat-number">${resolvedCount}</span></div>
      </div>
    </div>
    <div class="toolbar">
      <div class="filter-tabs" role="group" aria-label="Filter tickets by status">
        ${filters.map((filter) => `<button class="filter-tab${state.filter === filter ? " is-active" : ""}" type="button" data-action="filter" data-filter="${escapeHtml(filter)}">${escapeHtml(filter)} <span>${filter === "All" ? state.tickets.length : state.tickets.filter((ticket) => ticketStatus(ticket) === filter).length}</span></button>`).join("")}
      </div>
      <div class="search-controls">
        <label class="search-wrap"><span class="search-icon" aria-hidden="true">⌕</span><span class="sr-only">Search tickets</span>
          <input class="search-input" type="search" placeholder="Search ID, subject, or keyword…" value="${escapeHtml(state.search)}" data-input="search">
        </label>
        <label><span class="sr-only">Filter by category</span><select class="control category-select" data-input="category">
          <option>All categories</option>${CATEGORIES.map((category) => `<option${state.category === category ? " selected" : ""}>${escapeHtml(category)}</option>`).join("")}
        </select></label>
      </div>
    </div>
    ${state.loading
      ? `<div class="loading">Loading your tickets…</div>`
      : tickets.length
        ? `<div class="ticket-list">${tickets.map(ticketCard).join("")}</div>`
        : `<div class="empty-state"><h2>${state.tickets.length ? "No matching tickets" : "No support requests yet"}</h2><p>${state.tickets.length ? "Try changing your search or filters." : "When you submit a request, it will appear here."}</p><button class="button" type="button" data-action="create">＋ Submit a request</button></div>`}`;
  shell(content);
}

function createPage() {
  shell(`<div class="page-heading">
      <div><h1>Submit a support ticket</h1><p>Tell us what you need help with. A specialist usually responds within 2 hours.</p></div>
    </div>
    <form class="ticket-form-card form-stack" data-form="create-ticket">
      <div class="field">
        <label for="ticket-category">Category</label>
        <select class="control" id="ticket-category" name="category" required>
          ${CATEGORIES.map((category) => `<option>${escapeHtml(category)}</option>`).join("")}
        </select>
        <p class="field-hint">Helps route your request to the right support queue.</p>
      </div>
      <div class="field">
        <label for="ticket-subject">Subject</label>
        <input class="control" id="ticket-subject" name="subject" maxlength="160" placeholder="e.g. Duplicate charge on monthly invoice" required>
        <p class="field-hint">Summarize the issue in one concise line.</p>
      </div>
      <div class="field">
        <label for="ticket-description">Description</label>
        <textarea class="textarea" id="ticket-description" name="description" minlength="10" placeholder="Include order IDs, error messages, or steps to reproduce…" required></textarea>
        <p class="field-hint">Avoid sharing full payment card numbers or passwords.</p>
      </div>
      <div class="form-actions">
        <button class="button button-muted" type="button" data-action="dashboard">Cancel</button>
        <button class="button" type="submit" ${state.loading ? "disabled" : ""}>${state.loading ? "Creating…" : "➤ &nbsp; Create ticket"}</button>
      </div>
    </form>`);
}

function messageMarkup(message) {
  const author = message.author_name ?? message.user_name ?? message.author?.name ?? message.sender_name ?? "Support";
  const content = message.message ?? message.content ?? message.body ?? "";
  const date = message.created_at ?? message.createdAt;
  return `<article class="message">
    <div class="message-header"><span class="message-author">${escapeHtml(author)}</span><time>${formatDateTime(date)}</time></div>
    <p>${escapeHtml(content)}</p>
  </article>`;
}

function ticketHistory(ticket) {
  if (Array.isArray(ticket.history) && ticket.history.length) {
    return ticket.history.map((item) => `<li class="history-item">${escapeHtml(item.description ?? item.action ?? item.message ?? "Ticket updated")}<time>${formatDateTime(item.created_at ?? item.createdAt)}</time></li>`).join("");
  }
  const events = [];
  if (ticket.created_at) events.push({ label: "Ticket created", date: ticket.created_at });
  if (ticket.status) events.push({ label: `Status: ${normalizeStatus(ticket.status)}`, date: ticket.updated_at ?? ticket.created_at });
  if (ticketMessages(ticket).length) events.push({ label: `${ticketMessages(ticket).length} message${ticketMessages(ticket).length === 1 ? "" : "s"} on this ticket`, date: ticket.updated_at });
  return events.map((item) => `<li class="history-item">${escapeHtml(item.label)}<time>${formatDateTime(item.date)}</time></li>`).join("");
}

function detailPage(ticket) {
  const id = ticketId(ticket);
  const messages = ticketMessages(ticket);
  const name = state.user?.name || state.user?.full_name || state.user?.email || "You";
  const author = ticket.user?.name ?? ticket.requester_name ?? name;
  const content = `<div class="breadcrumbs">
      <button type="button" data-action="dashboard">← &nbsp; My tickets</button><span>/</span><span>${escapeHtml(id ? `LP-${String(id).replace(/^LP-/i, "")}` : "Ticket details")}</span>
    </div>
    <section class="detail-hero">
      <div class="detail-hero-top"><span>${escapeHtml(id ? `LP-${String(id).replace(/^LP-/i, "")}` : "Ticket")} &nbsp;/&nbsp; ${escapeHtml(ticketCategory(ticket))}</span>${statusBadge(ticket.status)}</div>
      <h1>${escapeHtml(ticket.subject || "Untitled ticket")}</h1>
      <p>${escapeHtml(ticket.description || "No description provided.")}</p>
    </section>
    <div class="detail-grid">
      <div class="detail-main">
        <section class="section-card">
          <div class="section-heading"><h2>Messages</h2><span class="muted-label">${messages.length} ${messages.length === 1 ? "message" : "messages"}</span></div>
          ${messages.length ? messages.map(messageMarkup).join("") : `<p class="field-hint">No messages yet. Send a follow-up below if you need to add more detail.</p>`}
        </section>
        <section class="section-card">
          <div class="section-heading"><h2>Add a follow-up message</h2></div>
          <form class="form-stack" data-form="message">
            <div class="field"><label class="sr-only" for="follow-up">Message</label><textarea class="textarea" id="follow-up" name="message" minlength="1" placeholder="Write a reply or share additional details…" required></textarea></div>
            <div class="form-actions"><button class="button" type="submit" ${state.loading ? "disabled" : ""}>➤ &nbsp; Send reply</button></div>
          </form>
        </section>
      </div>
      <aside class="detail-aside">
        <section class="section-card">
          <h2>Update status</h2>
          <form class="status-form" data-form="status">
            <label class="sr-only" for="ticket-status">Ticket status</label>
            <select class="control" id="ticket-status" name="status">${STATUSES.map((status) => `<option${ticketStatus(ticket) === status ? " selected" : ""}>${status}</option>`).join("")}</select>
            <button class="button button-muted" type="submit" ${state.loading ? "disabled" : ""}>Save status</button>
          </form>
        </section>
        <section class="section-card">
          <h2>Details</h2>
          <div class="detail-data">
            <div class="detail-meta-row"><span>Requester</span><strong>${escapeHtml(author)}</strong></div>
            <div class="detail-meta-row"><span>Created</span><strong>${formatDate(ticket.created_at ?? ticket.createdAt, { month: "short", day: "numeric", year: "numeric" })}</strong></div>
            <div class="detail-meta-row"><span>Last updated</span><strong>${formatDateTime(ticket.updated_at ?? ticket.updatedAt)}</strong></div>
          </div>
        </section>
        <section class="section-card">
          <h2>Ticket history</h2>
          <ul class="history-list">${ticketHistory(ticket) || `<li class="history-item">Ticket submitted<time>History will appear here as the ticket is updated.</time></li>`}</ul>
        </section>
      </aside>
    </div>`;
  shell(content);
}

function render() {
  if (state.view === "auth") {
    authPage();
    return;
  }
  if (state.view === "create") {
    createPage();
    return;
  }
  if (state.view === "detail" && state.ticket) {
    detailPage(state.ticket);
    return;
  }
  dashboardPage();
}

async function apiRequest(path, options = {}) {
  const headers = { Accept: "application/json", ...options.headers };
  if (options.body) headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers,
      body: options.body ? JSON.stringify(options.body) : undefined
    });
  } catch (error) {
    state.connection = "disconnected";
    throw new Error(`Could not connect to FastAPI at ${API_BASE_URL}. Start the backend and check its CORS settings.`);
  }

  state.connection = "connected";
  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }
  if (!response.ok) {
    const detail = data?.detail ?? data?.message ?? `Request failed (${response.status})`;
    throw new Error(Array.isArray(detail) ? detail.map((item) => item.msg ?? JSON.stringify(item)).join(", ") : String(detail));
  }
  return data;
}

function unwrapObject(data, keys) {
  if (!data || typeof data !== "object") return data;
  for (const key of keys) {
    if (data[key] && typeof data[key] === "object") return data[key];
  }
  return data;
}

function unwrapList(data, keys) {
  if (Array.isArray(data)) return data;
  for (const key of keys) {
    if (Array.isArray(data?.[key])) return data[key];
  }
  if (data?.data && typeof data.data === "object") return unwrapList(data.data, keys);
  throw new Error("FastAPI returned an unexpected response while loading tickets.");
}

function currentUserId() {
  const id = state.user?.id;
  if (id === undefined || id === null || String(id).trim() === "") {
    throw new Error("Your account ID is missing. Please sign in again.");
  }
  return id;
}

function currentUserIdQuery() {
  return `user_id=${encodeURIComponent(String(currentUserId()))}`;
}

async function loadTickets() {
  state.loading = true;
  state.notice = "";
  render();
  try {
    const data = await apiRequest(`/tickets?${currentUserIdQuery()}`);
    state.tickets = unwrapList(data, ["tickets", "items", "results"]);
  } catch (error) {
    state.notice = error.message;
    state.noticeType = "error";
  } finally {
    state.loading = false;
    render();
  }
}

async function openTicket(id) {
  state.view = "detail";
  state.ticket = state.tickets.find((ticket) => String(ticketId(ticket)) === String(id)) || null;
  state.loading = true;
  state.notice = "";
  render();
  try {
    const data = await apiRequest(`/tickets/${encodeURIComponent(id)}?${currentUserIdQuery()}`);
    state.ticket = unwrapObject(data, ["ticket", "data"]);
  } catch (error) {
    state.notice = error.message;
    state.noticeType = "error";
    if (!state.ticket) state.view = "dashboard";
  } finally {
    state.loading = false;
    render();
  }
}

async function refreshTicket(id) {
  const data = await apiRequest(`/tickets/${encodeURIComponent(id)}?${currentUserIdQuery()}`);
  state.ticket = unwrapObject(data, ["ticket", "data"]);
  const index = state.tickets.findIndex((ticket) => String(ticketId(ticket)) === String(id));
  if (index >= 0) state.tickets[index] = state.ticket;
}

async function handleAuth(form) {
  const values = Object.fromEntries(new FormData(form).entries());
  const endpoint = state.authMode === "login" ? "/auth/login" : "/auth/register";
  const data = await apiRequest(endpoint, { method: "POST", body: values });
  const user = unwrapObject(data, ["user", "data"]);
  if (!user || typeof user !== "object" || user.id === undefined || user.id === null || String(user.id).trim() === "") {
    throw new Error("FastAPI auth response must include the user's id.");
  }
  state.user = {
    id: user.id,
    name: user.name ?? user.full_name ?? values.name ?? values.email,
    email: user.email ?? values.email
  };
  state.view = "dashboard";
  state.notice = state.authMode === "register" ? "Your account has been created." : "";
  state.noticeType = "success";
  await loadTickets();
}

async function handleCreateTicket(form) {
  const values = Object.fromEntries(new FormData(form).entries());
  const data = await apiRequest("/tickets", {
    method: "POST",
    body: { ...values, user_id: currentUserId() }
  });
  const ticket = unwrapObject(data, ["ticket", "data"]);
  state.notice = "Your support ticket was created.";
  state.noticeType = "success";
  if (ticket && ticketId(ticket)) {
    state.tickets.unshift(ticket);
    state.ticket = ticket;
    state.view = "detail";
    render();
    return;
  }
  state.view = "dashboard";
  await loadTickets();
}

async function handleMessage(form) {
  const values = Object.fromEntries(new FormData(form).entries());
  const id = ticketId(state.ticket);
  await apiRequest(`/tickets/${encodeURIComponent(id)}/messages`, {
    method: "POST",
    body: { ...values, user_id: currentUserId() }
  });
  await refreshTicket(id);
  state.notice = "Your message has been sent.";
  state.noticeType = "success";
  render();
}

async function handleStatus(form) {
  const values = Object.fromEntries(new FormData(form).entries());
  const id = ticketId(state.ticket);
  const data = await apiRequest(`/tickets/${encodeURIComponent(id)}?${currentUserIdQuery()}`, {
    method: "PATCH",
    body: values
  });
  const updatedTicket = unwrapObject(data, ["ticket", "data"]);
  if (updatedTicket && typeof updatedTicket === "object" && !Array.isArray(updatedTicket) &&
      (ticketId(updatedTicket) !== "" || updatedTicket.subject)) {
    state.ticket = updatedTicket;
  } else {
    await refreshTicket(id);
  }
  const index = state.tickets.findIndex((ticket) => String(ticketId(ticket)) === String(id));
  if (index >= 0) state.tickets[index] = state.ticket;
  state.notice = "Ticket status updated.";
  state.noticeType = "success";
  render();
}

function showNotice(message, type = "error") {
  state.notice = message;
  state.noticeType = type;
  render();
}

app.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-action]");
  if (!button) return;
  const action = button.dataset.action;

  if (action === "auth-login" || action === "auth-register") {
    state.authMode = action === "auth-login" ? "login" : "register";
    state.notice = "";
    render();
  } else if (action === "toggle-password") {
    const input = document.querySelector("#auth-password");
    if (input) {
      input.type = input.type === "password" ? "text" : "password";
      button.textContent = input.type === "password" ? "Show" : "Hide";
      button.setAttribute("aria-label", input.type === "password" ? "Show password" : "Hide password");
    }
  } else if (action === "forgot-password") {
    showNotice("Password reset is not available yet. Please contact your support team.");
  } else if (action === "dashboard" || action === "home") {
    state.view = state.user ? "dashboard" : "auth";
    state.notice = "";
    if (state.user) await loadTickets();
    else render();
  } else if (action === "create") {
    state.view = "create";
    state.notice = "";
    render();
  } else if (action === "filter") {
    state.filter = button.dataset.filter;
    render();
  } else if (action === "open-ticket") {
    event.preventDefault();
    await openTicket(button.dataset.ticketId);
  }
});

app.addEventListener("input", (event) => {
  if (event.target.matches('[data-input="search"]')) {
    const cursor = event.target.selectionStart;
    state.search = event.target.value;
    dashboardPage();
    const input = app.querySelector('[data-input="search"]');
    input.focus();
    input.setSelectionRange(cursor, cursor);
  }
});

app.addEventListener("change", (event) => {
  if (event.target.matches('[data-input="category"]')) {
    state.category = event.target.value;
    render();
  }
});

app.addEventListener("submit", async (event) => {
  const form = event.target.closest("form[data-form]");
  if (!form) return;
  event.preventDefault();
  state.loading = true;
  state.notice = "";
  render();
  try {
    if (form.dataset.form === "auth") await handleAuth(form);
    if (form.dataset.form === "create-ticket") await handleCreateTicket(form);
    if (form.dataset.form === "message") await handleMessage(form);
    if (form.dataset.form === "status") await handleStatus(form);
  } catch (error) {
    state.notice = error.message;
    state.noticeType = "error";
  } finally {
    state.loading = false;
    render();
  }
});

render();
