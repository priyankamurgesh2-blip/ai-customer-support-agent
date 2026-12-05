

import os
from datetime import datetime

import pandas as pd
import streamlit as st


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="HelpMate AI | Customer Support",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- SESSION DATA ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "tickets" not in st.session_state:
    st.session_state.tickets = []


# ---------------- PROFESSIONAL DESIGN ----------------

st.markdown("""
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
    padding-bottom: 2rem;
}

/* HERO */

.hero {
    background: linear-gradient(120deg, #38204f, #8055a6);
    padding: 45px 35px;
    border-radius: 24px;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #eee4f7 !important;
    font-size: 16px;
}

/* CARDS */

.panel, .metric {
    background: white;
    border: 1px solid #e9e0f0;
    padding: 22px;
    border-radius: 18px;
    margin-bottom: 16px;
}

.metric h2 {
    color: #654080 !important;
    margin: 0;
}

.metric p {
    color: #80748b !important;
    margin-bottom: 0;
}

/* TEXT */

h1, h2, h3, h4, p, label {
    color: #30243d;
}

/* BUTTONS */

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background: #704994 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 16px;
}

/* Force all button text and icons to white */

.stButton button *,
.stFormSubmitButton button *,
.stDownloadButton button * {
    color: #ffffff !important;
    fill: #ffffff !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #49305f !important;
    color: #ffffff !important;
}

/* INPUTS */

input, textarea,
[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #30243d !important;
}

input::placeholder,
textarea::placeholder {
    color: #81768b !important;
    opacity: 1 !important;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #ffffff !important;
    border: 1px solid #e5d9ed !important;
    border-radius: 16px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] li {
    color: #30243d !important;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: #ffffff !important;
    border: 1px solid #d9c9e7 !important;
    border-radius: 14px !important;
}

[data-testid="stChatInput"] textarea {
    color: #30243d !important;
    caret-color: #704994 !important;
}

/* ALL ALERT MESSAGES */

[data-testid="stAlert"] {
    background: #ffffff !important;
    border: 1px solid #d9c9e7 !important;
    border-radius: 12px !important;
    padding: 14px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #30243d !important;
}

/* SUCCESS MESSAGE */

[data-testid="stAlert"][kind="success"] {
    background: #eaf7ef !important;
    border: 1px solid #9ed3b1 !important;
}

/* ERROR MESSAGE */

[data-testid="stAlert"][kind="error"] {
    background: #fff0f0 !important;
    border: 1px solid #e6aaaa !important;
}

[data-testid="stAlert"][kind="error"] p,
[data-testid="stAlert"][kind="error"] div,
[data-testid="stAlert"][kind="error"] span {
    color: #8b2020 !important;
}

/* INFO MESSAGE */

[data-testid="stAlert"][kind="info"] {
    background: #f0f4ff !important;
    border: 1px solid #b8c9ed !important;
}

/* WARNING MESSAGE */

[data-testid="stAlert"][kind="warning"] {
    background: #fff7e8 !important;
    border: 1px solid #e8d09a !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #211f20;
}

[data-testid="stSidebar"] * {
    color: #f7f2fa;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("## 💜 HelpMate AI")
st.sidebar.caption("CUSTOMER SUPPORT PLATFORM")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Chat Support", "Contact Us", "Support Dashboard"]
)

st.sidebar.markdown("---")
st.sidebar.caption("Smart support. Simple experience.")


# ---------------- CHATBOT ANSWER ENGINE ----------------

def get_answer(question):

    q = question.lower().strip()

    # GREETINGS

    if any(x in q for x in [
        "hello", "hi", "hey", "namaste",
        "good morning", "good evening"
    ]):
        return (
            "Hello! 👋 Welcome to HelpMate AI.\n\n"
            "I'm here to help you with customer support, "
            "payments, orders, account access and property enquiries.\n\n"
            "How can I help you today?"
        )

    # PROPERTY SUPPORT

    property_words = [
        "property", "plot", "site", "house", "flat",
        "apartment", "villa", "bhk", "real estate",
        "vijayawada", "guntur", "site visit",
        "land", "home"
    ]

    if any(x in q for x in property_words):
        return (
            "Sure! 🏡 I'd be happy to help with your property enquiry.\n\n"
            "I can help you with:\n\n"
            "• Residential plots\n"
            "• Flats and apartments\n"
            "• Independent houses\n"
            "• Villas\n"
            "• Site visit requests\n\n"
            "Please tell me your preferred location and budget.\n\n"
            "For available properties and confirmed site visits, "
            "please submit your details through our Contact Us page.\n\n"
            "Note: This HelpMate demo does not yet connect to a live "
            "property listings database."
        )

    # PRICING

    if any(x in q for x in [
        "price", "cost", "pricing", "fee", "charges"
    ]):
        return (
            "Our pricing depends on the product or service you choose.\n\n"
            "Please tell me which service you are asking about, "
            "or submit your question through the Contact Us page."
        )

    # REFUNDS

    if any(x in q for x in [
        "refund", "money back", "return"
    ]):
        return (
            "I can help with refund-related questions. 💜\n\n"
            "Please submit your request through the Contact Us page "
            "with your transaction reference and a short explanation.\n\n"
            "Never share your password or OTP."
        )

    # ORDERS

    if any(x in q for x in [
        "order", "delivery", "shipping", "track"
    ]):
        return (
            "For order and delivery updates, please submit your order "
            "reference through the Contact Us form.\n\n"
            "Our support team can review your request."
        )

    # ACCOUNT

    if any(x in q for x in [
        "account", "login", "password", "sign in"
    ]):
        return (
            "Having trouble accessing your account?\n\n"
            "1. Check your login details.\n"
            "2. Try resetting your password.\n"
            "3. If the issue continues, contact our support team.\n\n"
            "Never share your password or OTP."
        )

    # PAYMENT

    if any(x in q for x in [
        "payment", "paid", "transaction", "upi"
    ]):
        return (
            "For payment-related issues, please submit your "
            "transaction reference through the Contact Us form.\n\n"
            "Never share your password, card PIN or OTP."
        )

    # CONTACT

    if any(x in q for x in [
        "contact", "phone", "email", "support", "agent"
    ]):
        return (
            "You can contact our support team through the "
            "Contact Us page.\n\n"
            "Please provide a valid email address so the team "
            "can follow up with you."
        )

    # THANK YOU

    if any(x in q for x in ["thank", "thanks"]):
        return "You're welcome! 😊 I'm happy to help."

    # GOODBYE

    if any(x in q for x in ["bye", "goodbye"]):
        return (
            "Thank you for visiting HelpMate AI. "
            "Have a wonderful day! 💜"
        )

    # DEFAULT RESPONSE

    return (
        "I'd like to help you with that. 😊\n\n"
        "Could you please share a little more detail about your question?\n\n"
        "If you need personal assistance, submit your request "
        "through the Contact Us page."
    )


# ---------------- HOME PAGE ----------------

if page == "Home":

    st.markdown("""
    <div class="hero">
        <p>WELCOME TO HELPMATE AI</p>
        <h1>We're here to help you.</h1>
        <p>
        Get quick answers, explore common questions
        and connect with our support team.
        </p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        st.markdown("""
        <div class="metric">
            <h2>24/7</h2>
            <p>Instant assistance</p>
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown("""
        <div class="metric">
            <h2>01</h2>
            <p>Smart chat assistant</p>
        </div>
        """, unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="metric">
            <h2>Easy</h2>
            <p>Customer support</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.header("How can we help you?")

    x, y = st.columns(2)

    with x:
        st.markdown("""
        <div class="panel">
            <h3>💬 Chat Support</h3>
            <p>Ask questions and get instant automated answers.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start chatting", use_container_width=True):
            st.session_state.page = "Chat Support"
            st.rerun()

    with y:
        st.markdown("""
        <div class="panel">
            <h3>📩 Contact Our Team</h3>
            <p>Send your question to our customer support team.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Contact us", use_container_width=True):
            st.session_state.page = "Contact Us"
            st.rerun()

    st.subheader("Frequently Asked Questions")

    faqs = [
        (
            "How can I get support?",
            "Visit our Chat Support or Contact Us page."
        ),
        (
            "How do refunds work?",
            "Submit your refund request through our Contact Us form."
        ),
        (
            "How can I track an order?",
            "Share your order details through our Contact Us form."
        ),
        (
            "What if I cannot log in?",
            "Try resetting your password or contact our support team."
        ),
        (
            "Can I ask about properties?",
            "Yes. Ask about plots, flats, houses, locations or site visits."
        )
    ]

    for question, answer in faqs:
        with st.expander(question):
            st.write(answer)


# ---------------- CHAT SUPPORT PAGE ----------------

elif page == "Chat Support":

    st.title("💬 Chat with HelpMate")
    st.caption("Your support assistant is ready to help.")

    if not st.session_state.messages:
        st.info(
            "Hello! 👋 Welcome to HelpMate AI.\n\n"
            "Ask me about payments, orders, refunds, account access "
            "or property-related enquiries."
        )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Type your question here...")

    if prompt:

        answer = get_answer(prompt)

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


# ---------------- CONTACT US PAGE ----------------

elif page == "Contact Us":

    st.title("📩 Contact Our Support Team")

    st.write(
        "Tell us what you need help with. "
        "Our team can review your request."
    )

    with st.form("contact_form", clear_on_submit=True):

        name = st.text_input("Full name")

        email = st.text_input("Email address")

        subject = st.selectbox(
            "What do you need help with?",
            [
                "General question",
                "Property enquiry",
                "Site visit request",
                "Payment issue",
                "Order issue",
                "Refund request",
                "Account problem",
                "Other"
            ]
        )

        message = st.text_area("Describe your issue")

        submit = st.form_submit_button(
            "Submit support request",
            use_container_width=True
        )

        if submit:

            if (
                not name.strip()
                or "@" not in email
                or not message.strip()
            ):

                st.error(
                    "Please enter your name, a valid email address "
                    "and your message."
                )

            else:

                ticket = {
                    "Name": name.strip(),
                    "Email": email.strip(),
                    "Subject": subject,
                    "Message": message.strip(),
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Status": "New"
                }

                st.session_state.tickets.append(ticket)

                st.success(
                    "Your support request has been recorded successfully! 💜"
                )

                st.info(
                    "Demo limitation: requests are currently stored "
                    "only during the active app session. "
                    "Persistent database storage is a future upgrade."
                )


# ---------------- SUPPORT DASHBOARD ----------------

elif page == "Support Dashboard":

    st.title("🔐 Support Dashboard")

    st.caption("Private workspace for customer support requests.")

    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if not admin_password:

        st.warning(
            "Dashboard login is not configured yet. "
            "Add ADMIN_PASSWORD in your Render environment variables "
            "to activate it."
        )

    else:

        entered_password = st.text_input(
            "Admin password",
            type="password"
        )

        if entered_password == admin_password:

            st.success("Administrator access granted.")

            tickets = st.session_state.tickets

            a, b = st.columns(2)

            with a:
                st.metric("Total requests", len(tickets))

            with b:
                st.metric(
                    "New requests",
                    sum(
                        1 for ticket in tickets
                        if ticket["Status"] == "New"
                    )
                )

            if tickets:

                df = pd.DataFrame(tickets)

                st.subheader("Customer requests")

                st.dataframe(
                    df,
                    use_container_width=True
                )

                csv_data = df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇ Download support requests",
                    data=csv_data,
                    file_name="support_requests.csv",
                    mime="text/csv"
                )

            else:

                st.info(
                    "No support requests have been submitted yet."
                )

        else:

            st.info("Enter the correct admin password to continue.")


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    """
    <center>
    💜 HelpMate AI · Smart Support. Simple Experience.
    </center>
    """,
    unsafe_allow_html=True
)
