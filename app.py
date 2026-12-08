

import os
import re
import hmac
import html

import pandas as pd
import psycopg
import streamlit as st


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="HelpMate AI | Customer Support",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# 2. DATABASE
# =====================================================
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing in Render Environment.")

    return psycopg.connect(DATABASE_URL, connect_timeout=10)


def init_database():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS helpmate_tickets (
                    id BIGSERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'New'
                );
            """)


def save_ticket(name, email, subject, message):
    init_database()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO helpmate_tickets
                (name, email, subject, message, status)
                VALUES (%s, %s, %s, %s, 'New')
                RETURNING id;
            """, (name, email, subject, message))

            return cur.fetchone()[0]


def get_tickets():
    init_database()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, email, subject, message,
                       created_at, status
                FROM helpmate_tickets
                ORDER BY created_at DESC, id DESC;
            """)

            rows = cur.fetchall()

    columns = [
        "Ticket ID", "Name", "Email", "Subject",
        "Message", "Created At", "Status"
    ]

    return pd.DataFrame(rows, columns=columns)


def update_ticket_status(ticket_id, status):
    allowed_statuses = ["New", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        raise ValueError("Invalid ticket status.")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE helpmate_tickets
                SET status = %s
                WHERE id = %s;
            """, (status, ticket_id))


# =====================================================
# 3. SESSION STATE AND NAVIGATION
# =====================================================
PAGES = [
    "Home",
    "Chat Support",
    "Contact Us",
    "Support Dashboard",
]

PAGE_LABELS = {
    "Home": "🏠  Home",
    "Chat Support": "💬  Chat Support",
    "Contact Us": "✉️  Contact Us",
    "Support Dashboard": "📊  Support Dashboard",
}

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "nav_choice" not in st.session_state:
    st.session_state.nav_choice = "Home"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if "login_error" not in st.session_state:
    st.session_state.login_error = False


def sync_navigation():
    st.session_state.page = st.session_state.nav_choice


def navigate_to(target):
    st.session_state.page = target
    st.session_state.nav_choice = target


def logout_admin():
    st.session_state.admin_authenticated = False
    st.session_state.login_error = False
    st.session_state.admin_password_input = ""


def authenticate_admin():
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    entered_password = st.session_state.get(
        "admin_password_input", ""
    )

    if admin_password and hmac.compare_digest(
        entered_password, admin_password
    ):
        st.session_state.admin_authenticated = True
        st.session_state.login_error = False
    else:
        st.session_state.admin_authenticated = False
        st.session_state.login_error = True


# =====================================================
# 4. PROFESSIONAL PURPLE THEME
# =====================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f7f5fa;
    color: #30243d;
}

[data-testid="stHeader"] {
    background: #f7f5fa;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 2.5rem;
}

h1, h2, h3, h4, p, label {
    color: #30243d;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #30203f;
    border-right: 1px solid #49345d;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] hr {
    border-color: #59446b;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: #443052;
    padding: 12px 14px;
    border-radius: 10px;
    margin-bottom: 8px;
    border: 1px solid #5b456c;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #624477;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #ffffff !important;
    font-weight: 600;
}

/* SIDEBAR OPEN/CLOSE */
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stSidebarHeader"] button,
[data-testid="stHeader"] button {
    color: #54246f !important;
    background-color: #ffffff !important;
    border: 2px solid #7b3fa1 !important;
    border-radius: 10px !important;
    min-width: 38px !important;
    min-height: 38px !important;
    opacity: 1 !important;
    visibility: visible !important;
}

[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="stSidebarHeader"] svg,
[data-testid="stHeader"] button svg {
    color: #54246f !important;
    fill: #54246f !important;
    stroke: #54246f !important;
    opacity: 1 !important;
}

/* HERO */
.hero {
    background: linear-gradient(120deg, #38204f, #8055a6);
    padding: 42px 36px;
    border-radius: 22px;
    margin-bottom: 28px;
    box-shadow: 0 10px 28px rgba(62, 36, 83, 0.13);
}

.hero h1 {
    color: #ffffff !important;
    font-size: 38px;
    font-weight: 800;
    margin-bottom: 12px;
}

.hero p {
    color: #eee4f7 !important;
    font-size: 16px;
    line-height: 1.7;
    margin-bottom: 0;
}

/* CARDS */
.feature-card {
    background: #ffffff;
    border: 1px solid #e9e0f0;
    border-radius: 18px;
    padding: 24px;
    min-height: 175px;
    box-shadow: 0 5px 18px rgba(55, 35, 75, 0.05);
}

.feature-card h3 {
    color: #654080 !important;
    font-size: 19px;
    margin-top: 0;
}

.feature-card p {
    color: #62576b !important;
    line-height: 1.65;
}

/* METRICS */
.metric {
    background: #ffffff;
    border: 1px solid #e9e0f0;
    border-radius: 16px;
    padding: 20px;
    min-height: 105px;
    box-shadow: 0 4px 14px rgba(55, 35, 75, 0.04);
}

.metric h2 {
    color: #704994 !important;
    font-size: 30px;
    margin: 0;
}

.metric p {
    color: #62576b !important;
    margin: 5px 0 0 0;
}

/* BUTTONS */
.stApp button[kind="primary"],
.stApp button[kind="secondary"],
.stApp [data-testid="stFormSubmitButton"] button,
.stApp [data-testid="stDownloadButton"] button {
    background: #704994 !important;
    color: #ffffff !important;
    border: 1px solid #704994 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 42px;
}

.stApp button[kind="primary"] *,
.stApp button[kind="secondary"] *,
.stApp [data-testid="stFormSubmitButton"] button *,
.stApp [data-testid="stDownloadButton"] button * {
    color: #ffffff !important;
    fill: #ffffff !important;
}

.stApp button[kind="primary"]:hover,
.stApp button[kind="secondary"]:hover {
    background: #49305f !important;
    border-color: #49305f !important;
}

/* INPUTS */
.stApp input,
.stApp textarea {
    background: #ffffff !important;
    color: #30243d !important;
    border: 1px solid #d9c9e7 !important;
    border-radius: 9px !important;
}

.stApp input::placeholder,
.stApp textarea::placeholder {
    color: #81768b !important;
}

/* STATUS MESSAGES */
.hm-message {
    padding: 14px 17px;
    border-radius: 11px;
    margin: 12px 0 18px 0;
    font-weight: 600;
    border: 1px solid transparent;
}

.hm-success {
    background: #eaf7ef;
    color: #17643a !important;
    border-color: #b9e4c8;
}

.hm-error {
    background: #fff0f0;
    color: #9b2424 !important;
    border-color: #f0c1c1;
}

.hm-warning {
    background: #fff7e8;
    color: #80520a !important;
    border-color: #f1d7a4;
}

.hm-info {
    background: #f0eafa;
    color: #563777 !important;
    border-color: #d8c8eb;
}

/* CHAT */
.chat-user {
    background: #704994;
    color: #ffffff !important;
    padding: 13px 17px;
    border-radius: 16px 16px 3px 16px;
    margin: 10px 0 10px auto;
    max-width: 82%;
    width: fit-content;
    line-height: 1.6;
}

.chat-bot {
    background: #ffffff;
    color: #30243d !important;
    border: 1px solid #e9e0f0;
    padding: 13px 17px;
    border-radius: 16px 16px 16px 3px;
    margin: 10px auto 10px 0;
    max-width: 82%;
    width: fit-content;
    line-height: 1.6;
}

/* FOOTER */
.footer {
    text-align: center;
    color: #81768b;
    font-size: 13px;
    padding: 12px;
}

@media (max-width: 700px) {
    .hero {
        padding: 28px 22px;
    }

    .hero h1 {
        font-size: 29px;
    }

    .block-container {
        padding-top: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 5. MESSAGE HELPER
# =====================================================
def show_message(message, kind="info"):
    if kind not in ["success", "error", "warning", "info"]:
        kind = "info"

    safe_message = html.escape(str(message)).replace("\n", "<br>")

    st.markdown(
        f'<div class="hm-message hm-{kind}">{safe_message}</div>',
        unsafe_allow_html=True,
    )


# =====================================================
# 6. CHATBOT LOGIC
# =====================================================
def contains_keyword(text, keywords):
    for keyword in keywords:
        if " " in keyword:
            if keyword in text:
                return True
        elif re.search(r"\b" + re.escape(keyword) + r"\b", text):
            return True

    return False


def get_bot_reply(user_text):
    text = user_text.lower().strip()

    if contains_keyword(text, [
        "hi", "hello", "hey", "good morning",
        "good afternoon", "good evening",
    ]):
        return (
            "Hello! 👋 Welcome to HelpMate AI. "
            "How can I help you today?"
        )

    if contains_keyword(text, [
        "price", "pricing", "cost", "plan",
        "subscription", "fee",
    ]):
        return (
            "For pricing information, please share which product or "
            "service you are asking about. Our support team can also "
            "help through the Contact Us page."
        )

    if contains_keyword(text, [
        "refund", "refound", "refunded", "refunding", "refnd",
        "money back", "moneyback", "return",
    ]):
        return (
            "I'm sorry you are facing a refund issue. 💜 Refund eligibility "
            "depends on the order and applicable service terms. Please "
            "open Contact Us, choose Refund Request, and share your order "
            "ID and a short description. Our support team can review "
            "your request."
        )

    if contains_keyword(text, [
        "order", "delivery", "tracking", "shipment", "package",
    ]):
        return (
            "I can help with order questions. Please keep your order ID "
            "ready and send the details through Contact Us for a team "
            "member to check."
        )

    if contains_keyword(text, [
        "login", "log in", "password", "account", "sign in",
    ]):
        return (
            "For login or account access issues, check your email and "
            "password first. If the issue continues, contact our "
            "support team so they can assist you securely."
        )

    if contains_keyword(text, [
        "payment", "paid", "transaction", "billing", "invoice",
    ]):
        return (
            "For payment or billing issues, please share the transaction "
            "date and reference details through Contact Us. Never share "
            "your password, PIN, or full card details."
        )

    if contains_keyword(text, [
        "contact", "support team", "human", "agent", "person",
    ]):
        return (
            "You can reach our team using the Contact Us page. Submit "
            "your name, email, subject, and message. Your request will "
            "be saved for the support team."
        )

    if contains_keyword(text, ["thank", "thanks"]):
        return "You're welcome! 😊 I'm happy to help. Is there anything else?"

    if contains_keyword(text, ["bye", "goodbye", "see you"]):
        return (
            "Goodbye! 👋 Thank you for using HelpMate AI. "
            "Have a great day!"
        )

    if contains_keyword(text, ["help", "what can you do"]):
        return (
            "I can help with common questions about pricing, refunds, "
            "orders, payments, and account access. For anything specific, "
            "please use the Contact Us page."
        )

    return (
        "Thanks for your message. I don't have a reliable answer for "
        "that yet. Please use the Contact Us page and our support team "
        "can help you."
    )


# =====================================================
# 7. LEFT SIDEBAR NAVIGATION
# =====================================================
with st.sidebar:
    st.markdown("## 💜 HelpMate AI")
    st.markdown("**Customer Support Assistant**")
    st.markdown("---")
    st.markdown("### Navigation")

    st.radio(
        "Choose a page",
        options=PAGES,
        format_func=lambda page_name: PAGE_LABELS[page_name],
        key="nav_choice",
        label_visibility="collapsed",
        on_change=sync_navigation,
    )

    st.markdown("---")
    st.markdown("**Care • Support • Confidence**")
    st.caption("Your support companion")


page = st.session_state.page


# =====================================================
# 8. HOME PAGE
# =====================================================
if page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>Welcome to HelpMate AI 💜</h1>
        <p>Your support, made simple. Get quick answers, submit
        requests, and stay connected with our support team.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## How can we help you today?")
    st.write(
        "Choose a service below to get started. Our support assistant "
        "is here to make your experience easier."
    )

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>💬 Chat Support</h3>
            <p>Get quick answers to common questions about orders,
            payments, refunds, and account access.</p>
        </div>
        """, unsafe_allow_html=True)

        st.button(
            "Start a Conversation →",
            key="home_chat",
            use_container_width=True,
            on_click=navigate_to,
            args=("Chat Support",),
        )

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>✉️ Contact Our Team</h3>
            <p>Send a support request and let our team know
            how we can help you.</p>
        </div>
        """, unsafe_allow_html=True)

        st.button(
            "Submit a Request →",
            key="home_contact",
            use_container_width=True,
            on_click=navigate_to,
            args=("Contact Us",),
        )

    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Support Dashboard</h3>
            <p>Authorized staff can view customer tickets,
            update progress, and manage requests.</p>
        </div>
        """, unsafe_allow_html=True)

        st.button(
            "Open Dashboard →",
            key="home_dashboard",
            use_container_width=True,
            on_click=navigate_to,
            args=("Support Dashboard",),
        )

    st.markdown("")
    st.markdown("## Why HelpMate AI?")

    info1, info2 = st.columns(2)

    with info1:
        st.markdown("""
        <div class="feature-card">
            <h3>⚡ Quick Assistance</h3>
            <p>Find answers to frequently asked questions
            without waiting for a support representative.</p>
        </div>
        """, unsafe_allow_html=True)

    with info2:
        st.markdown("""
        <div class="feature-card">
            <h3>🔒 Organized Support</h3>
            <p>Support requests are stored so authorized staff
            can review and track their progress.</p>
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# 9. CHAT SUPPORT PAGE
# =====================================================
elif page == "Chat Support":

    st.markdown("""
    <div class="hero">
        <h1>Chat Support 💬</h1>
        <p>Ask a question and get help with common support topics.</p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([4, 1])

    with left:
        st.markdown("### Conversation")

    with right:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    if not st.session_state.messages:
        st.markdown(
            '<div class="chat-bot">💜 Hello! Welcome to HelpMate AI. '
            'How can I help you today?</div>',
            unsafe_allow_html=True,
        )

    for chat_message in st.session_state.messages:
        safe_text = html.escape(
            chat_message["content"]
        ).replace("\n", "<br>")

        if chat_message["role"] == "user":
            st.markdown(
                f'<div class="chat-user">{safe_text}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="chat-bot">💜 {safe_text}</div>',
                unsafe_allow_html=True,
            )

    with st.form("chat_form", clear_on_submit=True):
        user_message = st.text_input(
            "Your message",
            placeholder="Type your question here...",
        )

        send = st.form_submit_button(
            "Send Message",
            type="primary",
            use_container_width=True,
        )

    if send:
        if not user_message.strip():
            show_message("Please type a message first.", "warning")
        else:
            st.session_state.messages.append({
                "role": "user",
                "content": user_message.strip(),
            })

            reply = get_bot_reply(user_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": reply,
            })

            st.rerun()


# =====================================================
# 10. CONTACT US PAGE
# =====================================================
elif page == "Contact Us":

    st.markdown("""
    <div class="hero">
        <h1>Contact Our Team ✉️</h1>
        <p>Have a question or need assistance? Send us a message.
        Our team can review your support request.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## Submit a Support Request")
    st.write("Please provide your details so our team can assist you.")

    with st.form("contact_form", clear_on_submit=False):

        name = st.text_input(
            "Full Name",
            placeholder="Enter your name",
        )

        email = st.text_input(
            "Email Address",
            placeholder="you@example.com",
        )

        subject = st.selectbox(
            "Subject",
            [
                "General Enquiry",
                "Order Support",
                "Payment Issue",
                "Refund Request",
                "Account / Login Help",
                "Technical Issue",
                "Other",
            ],
        )

        message = st.text_area(
            "Your Message",
            placeholder="Describe how we can help you...",
            height=150,
        )

        submitted = st.form_submit_button(
            "Submit Request",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        name = name.strip()
        email = email.strip()
        message = message.strip()

        if not name or not email or not message:
            show_message(
                "Please fill in your name, email, and message.",
                "warning",
            )

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            show_message("Please enter a valid email address.", "error")

        else:
            try:
                ticket_id = save_ticket(name, email, subject, message)

                show_message(
                    f"Your request was submitted successfully! "
                    f"Your Ticket ID is #{ticket_id}.",
                    "success",
                )

            except Exception:
                show_message(
                    "We could not save your request right now. "
                    "Please check the database connection and try again.",
                    "error",
                )


# =====================================================
# 11. SUPPORT DASHBOARD
# =====================================================
elif page == "Support Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Support Dashboard 📊</h1>
        <p>Manage customer support requests and track ticket progress.</p>
    </div>
    """, unsafe_allow_html=True)

    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if not admin_password:
        show_message(
            "Admin access is not configured. Add ADMIN_PASSWORD "
            "in Render Environment.",
            "warning",
        )

    elif not st.session_state.admin_authenticated:

        st.markdown("## Staff Login")
        st.write(
            "Enter your administrator password to access customer tickets."
        )

        with st.form("admin_login_form"):
            st.text_input(
                "Admin Password",
                type="password",
                placeholder="Enter admin password",
                key="admin_password_input",
            )

            login_button = st.form_submit_button(
                "Sign In",
                type="primary",
                use_container_width=True,
            )

        if login_button:
            authenticate_admin()
            st.rerun()

        if st.session_state.login_error:
            show_message(
                "Incorrect admin password. Please try again.",
                "error",
            )

    else:

        top_left, top_right = st.columns([4, 1])

        with top_left:
            show_message("Admin access granted.", "success")

        with top_right:
            st.button(
                "Log Out",
                use_container_width=True,
                on_click=logout_admin,
            )

        try:
            tickets_df = get_tickets()

            # -----------------------------------------
            # DASHBOARD STATISTICS
            # -----------------------------------------
            total = len(tickets_df)

            new_count = int(
                (tickets_df["Status"] == "New").sum()
            )

            in_progress = int(
                (tickets_df["Status"] == "In Progress").sum()
            )

            resolved = int(
                (tickets_df["Status"] == "Resolved").sum()
            )

            m1, m2, m3, m4 = st.columns(4)

            with m1:
                st.markdown(
                    f'<div class="metric"><h2>{total}</h2>'
                    '<p>Total Tickets</p></div>',
                    unsafe_allow_html=True,
                )

            with m2:
                st.markdown(
                    f'<div class="metric"><h2>{new_count}</h2>'
                    '<p>New Tickets</p></div>',
                    unsafe_allow_html=True,
                )

            with m3:
                st.markdown(
                    f'<div class="metric"><h2>{in_progress}</h2>'
                    '<p>In Progress</p></div>',
                    unsafe_allow_html=True,
                )

            with m4:
                st.markdown(
                    f'<div class="metric"><h2>{resolved}</h2>'
                    '<p>Resolved</p></div>',
                    unsafe_allow_html=True,
                )

            # -----------------------------------------
            # TICKET ANALYTICS CHART
            # -----------------------------------------
            st.markdown("---")
            st.markdown("## 📈 Ticket Analytics")

            analytics_df = pd.DataFrame({
                "Status": ["New", "In Progress", "Resolved"],
                "Tickets": [new_count, in_progress, resolved],
            })

            st.bar_chart(
                analytics_df.set_index("Status"),
                use_container_width=True,
            )

            # -----------------------------------------
            # SEARCH AND FILTER
            # -----------------------------------------
            st.markdown("---")
            st.markdown("## 🔍 Search & Filter Tickets")

            search_col, status_col, date_col = st.columns([2, 1, 1])

            with search_col:
                search_text = st.text_input(
                    "Search by customer name or email",
                    placeholder="Type a name or email...",
                    key="ticket_search",
                )

            with status_col:
                status_filter = st.selectbox(
                    "Filter by Status",
                    [
                        "All",
                        "New",
                        "In Progress",
                        "Resolved",
                    ],
                    key="ticket_status_filter",
                )

            with date_col:
                date_filter = st.selectbox(
                    "Filter by Date",
                    [
                        "All dates",
                        "Today",
                        "This week",
                        "This month",
                    ],
                    key="ticket_date_filter",
                )

            filtered_df = tickets_df.copy()

            # Search filter
            if search_text.strip():
                search_value = search_text.strip()

                matches = (
                    filtered_df["Name"].str.contains(
                        search_value,
                        case=False,
                        na=False,
                        regex=False,
                    )
                    |
                    filtered_df["Email"].str.contains(
                        search_value,
                        case=False,
                        na=False,
                        regex=False,
                    )
                )

                filtered_df = filtered_df[matches]

            # Status filter
            if status_filter != "All":
                filtered_df = filtered_df[
                    filtered_df["Status"] == status_filter
                ]

            # Date filter
            filtered_df["Created At"] = pd.to_datetime(
                filtered_df["Created At"],
                errors="coerce",
            )

            today = pd.Timestamp.now().date()
            week_start = today - pd.Timedelta(days=today.weekday())

            if date_filter == "Today":
                filtered_df = filtered_df[
                    filtered_df["Created At"].dt.date == today
                ]

            elif date_filter == "This week":
                filtered_df = filtered_df[
                    filtered_df["Created At"].dt.date >= week_start
                ]
                filtered_df = filtered_df[
                    filtered_df["Created At"].dt.date <= today
                ]

            elif date_filter == "This month":
                filtered_df = filtered_df[
                    (filtered_df["Created At"].dt.year == today.year)
                    &
                    (filtered_df["Created At"].dt.month == today.month)
                ]

            st.caption(
                f"Showing {len(filtered_df)} of {total} tickets"
            )

            # -----------------------------------------
            # CUSTOMER TICKET TABLE
            # -----------------------------------------
            st.markdown("## Customer Tickets")

            if filtered_df.empty:
                show_message(
                    "No tickets match your search or selected filters.",
                    "info",
                )

            else:
                st.dataframe(
                    filtered_df.drop(columns=["Message"]),
                    use_container_width=True,
                    hide_index=True,
                )

                # -------------------------------------
                # VIEW AND UPDATE SELECTED TICKET
                # -------------------------------------
                st.markdown("## View and Update a Ticket")

                ticket_ids = filtered_df["Ticket ID"].tolist()

                selected_id = st.selectbox(
                    "Select Ticket ID",
                    ticket_ids,
                    key="selected_ticket_id",
                )

                selected_ticket = filtered_df[
                    filtered_df["Ticket ID"] == selected_id
                ].iloc[0]

                st.markdown("### Ticket Details")

                st.write(f"**Ticket ID:** #{selected_ticket['Ticket ID']}")
                st.write(f"**Name:** {selected_ticket['Name']}")
                st.write(f"**Email:** {selected_ticket['Email']}")
                st.write(f"**Subject:** {selected_ticket['Subject']}")
                st.write(f"**Message:** {selected_ticket['Message']}")
                st.write(f"**Created At:** {selected_ticket['Created At']}")
                st.write(f"**Current Status:** {selected_ticket['Status']}")

                status_options = [
                    "New",
                    "In Progress",
                    "Resolved",
                ]

                current_status = selected_ticket["Status"]

                status_index = (
                    status_options.index(current_status)
                    if current_status in status_options else 0
                )

                new_status = st.selectbox(
                    "Update Status",
                    status_options,
                    index=status_index,
                    key=f"status_{selected_id}",
                )

                if st.button(
                    "Save Ticket Status",
                    type="primary",
                ):
                    try:
                        update_ticket_status(
                            selected_id,
                            new_status,
                        )

                        show_message(
                            "Ticket status updated successfully.",
                            "success",
                        )

                        st.rerun()

                    except Exception:
                        show_message(
                            "Could not update the ticket status. "
                            "Please try again.",
                            "error",
                        )

            # -----------------------------------------
            # FILTERED CSV EXPORT
            # -----------------------------------------
            st.markdown("---")
            st.markdown("## 📥 Export Tickets")

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Filtered Tickets CSV",
                data=csv_data,
                file_name="helpmate_filtered_tickets.csv",
                mime="text/csv",
                use_container_width=True,
            )

        except Exception:
            show_message(
                "Could not load tickets from the database. "
                "Please check DATABASE_URL in Render Environment.",
                "error",
            )


# =====================================================
# 12. FOOTER
# =====================================================
st.markdown("---")

st.markdown("""
<div class="footer">
    💜 HelpMate AI &nbsp; | &nbsp; Care • Support • Confidence
    <br>
    Customer Support Assistant
</div>
""", unsafe_allow_html=True)
