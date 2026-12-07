
import os
import re
import hmac
import html
from datetime import datetime

import pandas as pd
import psycopg
import streamlit as st


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="HelpMate AI | Customer Support",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# DATABASE
# =========================================================
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()


def get_connection():
    """Open a PostgreSQL connection using Render's DATABASE_URL."""
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is missing. Add it in Render → Environment."
        )
    return psycopg.connect(DATABASE_URL, connect_timeout=10)


def init_database():
    """Create the HelpMate table if it does not already exist."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS helpmate_tickets (
                    id BIGSERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'New'
                );
                """
            )


def save_ticket(name, email, subject, message):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO helpmate_tickets
                    (name, email, subject, message, status)
                VALUES (%s, %s, %s, %s, 'New')
                RETURNING id;
                """,
                (name, email, subject, message),
            )
            ticket_id = cur.fetchone()[0]
    return ticket_id


def get_tickets():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name, email, subject, message, created_at, status
                FROM helpmate_tickets
                ORDER BY created_at DESC, id DESC;
                """
            )
            rows = cur.fetchall()

    columns = [
        "Ticket ID", "Name", "Email", "Subject",
        "Message", "Created At", "Status"
    ]
    return pd.DataFrame(rows, columns=columns)


def update_ticket_status(ticket_id, status):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE helpmate_tickets
                SET status = %s
                WHERE id = %s;
                """,
                (status, ticket_id),
            )


# =========================================================
# SESSION STATE
# =========================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "page" not in st.session_state:
    st.session_state.page = "Home"


# =========================================================
# CUSTOM MESSAGE BOXES
# =========================================================
def show_message(message, kind="info"):
    safe_message = html.escape(str(message)).replace("\n", "<br>")
    allowed = {"success", "error", "warning", "info"}
    kind = kind if kind in allowed else "info"

    st.markdown(
        f'<div class="hm-message hm-{kind}">{safe_message}</div>',
        unsafe_allow_html=True,
    )


# =========================================================
# PROFESSIONAL PURPLE DESIGN
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #f7f4fb;
        color: #30243d;
    }

    [data-testid="stHeader"] {
        background: #f7f4fb;
    }

    .block-container {
        max-width: 1150px;
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    h1, h2, h3, h4, p, label {
        color: #30243d;
    }

    .hero {
        background: linear-gradient(120deg, #38204f, #8055a6);
        padding: 42px 34px;
        border-radius: 24px;
        margin-bottom: 24px;
    }

    .hero h1 {
        color: #ffffff !important;
        font-size: 40px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .hero p {
        color: #eee4f7 !important;
        font-size: 16px;
        margin-bottom: 0;
    }

    .metric, .panel {
        background: #ffffff;
        border: 1px solid #e9e0f0;
        border-radius: 18px;
        padding: 22px;
        margin-bottom: 16px;
    }

    .metric h2 {
        color: #654080 !important;
        margin: 0;
        font-size: 30px;
    }

    .metric p {
        color: #594d63 !important;
        margin: 5px 0 0 0;
    }

    .feature-card {
        background: #ffffff;
        border: 1px solid #e9e0f0;
        border-radius: 18px;
        padding: 22px;
        min-height: 145px;
    }

    .feature-card h3 {
        color: #654080 !important;
        margin-top: 0;
    }

    .feature-card p {
        color: #594d63 !important;
    }

    .muted {
        color: #594d63 !important;
    }

    .hm-message {
        padding: 13px 16px;
        border-radius: 11px;
        margin: 10px 0 16px 0;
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

    .stApp button[kind="primary"],
    .stApp button[kind="secondary"],
    .stApp [data-testid="baseButton-primary"],
    .stApp [data-testid="baseButton-secondary"],
    .stApp [data-testid="stFormSubmitButton"] button,
    .stApp [data-testid="stDownloadButton"] button {
        background-color: #704994 !important;
        color: #ffffff !important;
        border: 1px solid #704994 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    .stApp button[kind="primary"] *,
    .stApp button[kind="secondary"] *,
    .stApp [data-testid="baseButton-primary"] *,
    .stApp [data-testid="baseButton-secondary"] *,
    .stApp [data-testid="stFormSubmitButton"] button *,
    .stApp [data-testid="stDownloadButton"] button * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    .stApp button[kind="primary"]:hover,
    .stApp button[kind="secondary"]:hover {
        background-color: #49305f !important;
        border-color: #49305f !important;
    }

    .stApp input, .stApp textarea {
        background: #ffffff !important;
        color: #30243d !important;
        border-color: #d9c9e7 !important;
    }

    .stApp input::placeholder,
    .stApp textarea::placeholder {
        color: #81768b !important;
    }

    [data-testid="stSidebar"] {
        background: #f0eafa;
        border-right: 1px solid #e1d5ed;
    }

    [data-testid="stSidebar"] * {
        color: #30243d;
    }

    [data-testid="stSidebar"] button {
        width: 100%;
        border-radius: 10px !important;
        text-align: left !important;
        margin-bottom: 7px;
    }

    .chat-user {
        background: #704994;
        color: white;
        padding: 12px 16px;
        border-radius: 15px 15px 3px 15px;
        margin: 8px 0 8px auto;
        max-width: 82%;
        width: fit-content;
    }

    .chat-bot {
        background: #ffffff;
        color: #30243d;
        border: 1px solid #e9e0f0;
        padding: 12px 16px;
        border-radius: 15px 15px 15px 3px;
        margin: 8px auto 8px 0;
        max-width: 82%;
        width: fit-content;
    }

    @media (max-width: 700px) {
        .hero {
            padding: 28px 22px;
        }

        .hero h1 {
            font-size: 30px;
        }

        .block-container {
            padding-top: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# LEFT SIDEBAR NAVIGATION
# =========================================================
nav_items = [
    ("🏠 Home", "Home"),
    ("💬 Chat Support", "Chat Support"),
    ("✉️ Contact Us", "Contact Us"),
    ("📊 Support Dashboard", "Support Dashboard"),
]

with st.sidebar:
    st.markdown("## 💜 HelpMate AI")
    st.caption("Customer Support Assistant")
    st.markdown("---")
    st.markdown("### Navigation")

    for nav_label, target_page in nav_items:
        if st.button(
            nav_label,
            key=f"sidebar_{target_page}",
            use_container_width=True,
        ):
            st.session_state.page = target_page
            st.rerun()

    st.markdown("---")
    st.caption("Care • Support • Confidence")


# =========================================================
# TOP NAVIGATION
# =========================================================
st.markdown("## 💜 HelpMate AI")
st.caption("Customer Support Assistant")

nav_cols = st.columns(4)

for col, (label, target_page) in zip(nav_cols, nav_items):
    with col:
        if st.button(
            label,
            key=f"top_{target_page}",
            use_container_width=True,
        ):
            st.session_state.page = target_page
            st.rerun()

page = st.session_state.page
st.markdown("---")


# =========================================================
# HOME
# =========================================================
if page == "Home":

    st.markdown(
        """
        <div class="hero">
            <h1>Welcome to HelpMate AI 💜</h1>
            <p>Your friendly customer support assistant — here to help
            you find answers, solve common issues, and contact our team.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("## Support made simple")

    st.write(
        "Get quick answers to common questions or send a message to "
        "our support team. We make it easier to get the help you need."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="feature-card">
                <h3>💬 Chat Support</h3>
                <p>Ask a question and get an instant answer to common
                customer support queries.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="feature-card">
                <h3>✉️ Contact Team</h3>
                <p>Submit a support request whenever you need personal
                assistance from the team.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            """
            <div class="feature-card">
                <h3>📊 Support Dashboard</h3>
                <p>Authorized staff can review support tickets and
                track their status.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")
    st.markdown("### Need help right now?")
    st.write(
        "Choose **Chat Support** or **Contact Us** from the navigation menu."
    )


# =========================================================
# CHAT SUPPORT
# =========================================================
elif page == "Chat Support":

    st.markdown(
        """
        <div class="hero">
            <h1>Chat Support 💬</h1>
            <p>Ask us anything. HelpMate is ready to assist you.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    def get_bot_reply(user_text):
        text = user_text.lower().strip()

        if any(word in text for word in [
            "hi", "hello", "hey", "good morning",
            "good afternoon", "good evening"
        ]):
            return (
                "Hello! 👋 Welcome to HelpMate AI. "
                "How can I help you today?"
            )

        if any(word in text for word in [
            "price", "pricing", "cost", "plan",
            "subscription", "fee"
        ]):
            return (
                "For pricing information, please share which product or "
                "service you are asking about. Our support team can also "
                "help through the Contact Us page."
            )

        refund_phrases = [
            "refund", "refound", "refunded", "refunding", "refnd",
            "money back", "moneyback", "return", "return my money",
            "get my money back", "want my money back", "cancel and refund",
        ]

        if any(phrase in text for phrase in refund_phrases):
            return (
                "I'm sorry you are facing a refund issue. 💜 Refund eligibility "
                "depends on the order and the applicable service terms. Please "
                "open Contact Us, choose Refund Request, and share your order "
                "ID and a short description. Our support team can review your "
                "request and guide you on the next steps."
            )

        if any(word in text for word in [
            "order", "delivery", "tracking",
            "shipment", "package"
        ]):
            return (
                "I can help with order questions. Please keep your order ID "
                "ready and send the details through Contact Us for a team "
                "member to check."
            )

        if any(word in text for word in [
            "login", "log in", "password",
            "account", "sign in"
        ]):
            return (
                "For login or account access issues, try checking your email "
                "and password first. If the issue continues, contact our "
                "support team so they can assist you securely."
            )

        if any(word in text for word in [
            "payment", "paid", "transaction",
            "billing", "invoice"
        ]):
            return (
                "For payment or billing issues, please share the transaction "
                "date and reference details through Contact Us. Never share "
                "your password, PIN, or full card details."
            )

        if any(word in text for word in [
            "contact", "support team",
            "human", "agent", "person"
        ]):
            return (
                "You can reach our team using the Contact Us page. Submit "
                "your name, email, subject, and message. Your request will "
                "be saved for the support team."
            )

        if any(word in text for word in ["thank", "thanks"]):
            return (
                "You're welcome! 😊 I'm happy to help. "
                "Is there anything else?"
            )

        if any(word in text for word in ["bye", "goodbye", "see you"]):
            return (
                "Goodbye! 👋 Thank you for using HelpMate AI. "
                "Have a great day!"
            )

        if any(word in text for word in ["help", "what can you do"]):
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

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    for message in st.session_state.messages:
        safe_text = html.escape(
            message["content"]
        ).replace("\n", "<br>")

        if message["role"] == "user":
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
        )

    if send:
        if not user_message.strip():
            show_message("Please type a message first.", "warning")

        else:
            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": user_message.strip(),
                }
            )

            reply = get_bot_reply(user_message)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": reply,
                }
            )

            st.rerun()


# =========================================================
# CONTACT US
# =========================================================
elif page == "Contact Us":

    st.markdown(
        """
        <div class="hero">
            <h1>Contact Our Team ✉️</h1>
            <p>Tell us what you need help with. Your support request
            will be saved securely for our team.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("### Submit a support request")

    with st.form("contact_form", clear_on_submit=True):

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
            height=140,
        )

        submitted = st.form_submit_button(
            "Submit Request",
            type="primary",
            use_container_width=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        name = name.strip()
        email = email.strip()
        message = message.strip()

        if not name or not email or not message:
            show_message(
                "Please fill in your name, email, and message.",
                "warning",
            )

        elif not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email,
        ):
            show_message(
                "Please enter a valid email address.",
                "error",
            )

        else:
            try:
                ticket_id = save_ticket(
                    name,
                    email,
                    subject,
                    message,
                )

                show_message(
                    f"Your request was submitted successfully! "
                    f"Ticket ID: #{ticket_id}",
                    "success",
                )

            except Exception:
                show_message(
                    "We could not save your request right now. Please try again "
                    "in a moment. If the issue continues, contact the site admin.",
                    "error",
                )


# =========================================================
# SUPPORT DASHBOARD
# =========================================================
elif page == "Support Dashboard":

    st.markdown(
        """
        <div class="hero">
            <h1>Support Dashboard 📊</h1>
            <p>View and manage customer support requests.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if not admin_password:
        show_message(
            "Admin access is not configured yet. Add ADMIN_PASSWORD in "
            "Render → Environment to protect this dashboard.",
            "warning",
        )

    else:
        entered_password = st.text_input(
            "Admin Password",
            type="password",
            placeholder="Enter admin password",
        )

        if entered_password and hmac.compare_digest(
            entered_password,
            admin_password,
        ):

            show_message(
                "Admin access granted.",
                "success",
            )

            try:
                tickets_df = get_tickets()

                total = len(tickets_df)

                new_count = (
                    int((tickets_df["Status"] == "New").sum())
                    if total else 0
                )

                in_progress = (
                    int((tickets_df["Status"] == "In Progress").sum())
                    if total else 0
                )

                resolved = (
                    int((tickets_df["Status"] == "Resolved").sum())
                    if total else 0
                )

                m1, m2, m3, m4 = st.columns(4)

                with m1:
                    st.markdown(
                        f'<div class="metric"><h2>{total}</h2>'
                        f'<p>Total Tickets</p></div>',
                        unsafe_allow_html=True,
                    )

                with m2:
                    st.markdown(
                        f'<div class="metric"><h2>{new_count}</h2>'
                        f'<p>New</p></div>',
                        unsafe_allow_html=True,
                    )

                with m3:
                    st.markdown(
                        f'<div class="metric"><h2>{in_progress}</h2>'
                        f'<p>In Progress</p></div>',
                        unsafe_allow_html=True,
                    )

                with m4:
                    st.markdown(
                        f'<div class="metric"><h2>{resolved}</h2>'
                        f'<p>Resolved</p></div>',
                        unsafe_allow_html=True,
                    )

                st.markdown("### Customer Tickets")

                if tickets_df.empty:
                    show_message(
                        "No support tickets have been submitted yet.",
                        "info",
                    )

                else:
                    display_df = tickets_df.drop(
                        columns=["Message"]
                    )

                    st.dataframe(
                        display_df,
                        use_container_width=True,
                        hide_index=True,
                    )

                    st.markdown("### View and update a ticket")

                    ticket_ids = tickets_df["Ticket ID"].tolist()

                    selected_id = st.selectbox(
                        "Select Ticket ID",
                        ticket_ids,
                    )

                    selected_ticket = tickets_df[
                        tickets_df["Ticket ID"] == selected_id
                    ].iloc[0]

                    st.write(f"**Name:** {selected_ticket['Name']}")
                    st.write(f"**Email:** {selected_ticket['Email']}")
                    st.write(f"**Subject:** {selected_ticket['Subject']}")
                    st.write(f"**Message:** {selected_ticket['Message']}")

                    current_status = selected_ticket["Status"]

                    status_options = [
                        "New",
                        "In Progress",
                        "Resolved",
                    ]

                    status_index = (
                        status_options.index(current_status)
                        if current_status in status_options else 0
                    )

                    new_status = st.selectbox(
                        "Update Status",
                        status_options,
                        index=status_index,
                    )

                    if st.button(
                        "Save Ticket Status",
                        type="primary",
                    ):
                        update_ticket_status(
                            selected_id,
                            new_status,
                        )

                        show_message(
                            "Ticket status updated successfully.",
                            "success",
                        )

                        st.rerun()

                    csv_data = tickets_df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        "Download Tickets CSV",
                        data=csv_data,
                        file_name="helpmate_tickets.csv",
                        mime="text/csv",
                    )

            except Exception:
                show_message(
                    "Could not load tickets from the database. Check that "
                    "DATABASE_URL is correctly configured in Render.",
                    "error",
                )

        elif entered_password:
            show_message(
                "Incorrect admin password.",
                "error",
            )


# =========================================================
# FOOTER
# =========================================================
st.markdown("---")

st.markdown(
    "<p style='text-align:center;color:#80748b;'>"
    "💜 HelpMate AI • Customer Support Assistant</p>",
    unsafe_allow_html=True,
)
