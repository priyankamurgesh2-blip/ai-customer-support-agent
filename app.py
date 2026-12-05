
import streamlit as st
import pandas as pd
from datetime import datetime
import os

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

# ---------------- DESIGN ----------------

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

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(120deg,#38204f,#8055a6);
    padding: 45px 35px;
    border-radius: 24px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #eee4f7;
    font-size: 16px;
}

.panel {
    background: white;
    border: 1px solid #e9e0f0;
    padding: 22px;
    border-radius: 18px;
    margin-bottom: 16px;
}

.metric {
    background: white;
    border: 1px solid #e9e0f0;
    padding: 20px;
    border-radius: 16px;
}

.metric h2 {
    color: #654080;
    margin: 0;
}

.metric p {
    color: #80748b;
    margin-bottom: 0;
}

.stButton button, .stFormSubmitButton button {
    background: #704994;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: 600;
}

.stButton button:hover, .stFormSubmitButton button:hover {
    background: #49305f;
    color: white;
}

input, textarea {
    background: white !important;
    color: #30243d !important;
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

# ---------------- ANSWER ENGINE ----------------

def get_answer(question):
    q = question.lower()

    if any(x in q for x in ["hello", "hi", "hey", "namaste"]):
        return "Hello! 👋 Welcome to HelpMate AI. How can I help you today?"

    if any(x in q for x in ["price", "cost", "pricing", "fee"]):
        return "Our pricing depends on the service you choose. Please contact our support team through the Contact Us page for more details."

    if any(x in q for x in ["refund", "money back", "return"]):
        return "We can help with refund-related questions. Please submit your details through the Contact Us page so our support team can review your request."

    if any(x in q for x in ["order", "delivery", "shipping", "track"]):
        return "For order and delivery updates, please share your order details through our Contact Us form."

    if any(x in q for x in ["account", "login", "password", "sign in"]):
        return "If you are having trouble accessing your account, try resetting your password. If the problem continues, contact our support team."

    if any(x in q for x in ["payment", "paid", "transaction"]):
        return "For payment-related issues, please provide your transaction details through the Contact Us form. Never share your password or OTP."

    if any(x in q for x in ["contact", "phone", "email", "support"]):
        return "You can reach our support team by submitting the Contact Us form on this website."

    if any(x in q for x in ["thank", "thanks"]):
        return "You're welcome! 😊 I'm happy to help."

    if any(x in q for x in ["bye", "goodbye"]):
        return "Thank you for visiting HelpMate AI. Have a wonderful day! 💜"

    return "I'm not completely sure about that question yet. Please submit it through our Contact Us form, and our support team can follow up with you."

# ---------------- HOME ----------------

if page == "Home":

    st.markdown("""
    <div class="hero">
        <p>WELCOME TO HELPMATE AI</p>
        <h1>We're here to help you.</h1>
        <p>Get quick answers, explore common questions and connect with our support team.</p>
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
        ("How can I get support?", "Visit our Chat Support or Contact Us page."),
        ("How do refunds work?", "Submit your refund request through our Contact Us form."),
        ("How can I track an order?", "Share your order details through our Contact Us form."),
        ("What if I cannot log in?", "Try resetting your password or contact our support team.")
    ]

    for question, answer in faqs:
        with st.expander(question):
            st.write(answer)

# ---------------- CHAT SUPPORT ----------------

elif page == "Chat Support":

    st.title("💬 Chat with HelpMate")
    st.caption("Our automated assistant is ready to help.")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    if not st.session_state.messages:
        st.info("Hello! 👋 Welcome to HelpMate AI. Ask me about pricing, payments, orders, refunds or account access.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    st.markdown('</div>', unsafe_allow_html=True)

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

# ---------------- CONTACT US ----------------

elif page == "Contact Us":

    st.title("📩 Contact Our Support Team")
    st.write("Tell us what you need help with. We'll record your request.")

    with st.form("contact_form", clear_on_submit=True):

        name = st.text_input("Full name")
        email = st.text_input("Email address")
        subject = st.selectbox(
            "What do you need help with?",
            ["General question", "Payment issue", "Order issue",
             "Refund request", "Account problem", "Other"]
        )

        message = st.text_area("Describe your issue")

        submit = st.form_submit_button(
            "Submit support request",
            use_container_width=True
        )

        if submit:
            if not name.strip() or "@" not in email or not message.strip():
                st.error("Please enter your name, a valid email address and your message.")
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

                st.success("Your support request has been recorded successfully! 💜")
                st.info("This demo records requests in the current app session. Persistent storage will be added in a later step.")

# ---------------- SUPPORT DASHBOARD ----------------

elif page == "Support Dashboard":

    st.title("🔐 Support Dashboard")
    st.caption("Private demo workspace for support requests.")

    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if not admin_password:
        st.warning("Dashboard login is not configured yet. Add ADMIN_PASSWORD in your hosting environment to activate it.")

    entered_password = st.text_input("Admin password", type="password")

    if admin_password and entered_password == admin_password:

        st.success("Administrator access granted.")

        tickets = st.session_state.tickets

        a, b = st.columns(2)

        with a:
            st.metric("Total requests", len(tickets))

        with b:
            st.metric("New requests", sum(1 for t in tickets if t["Status"] == "New"))

        if tickets:
            df = pd.DataFrame(tickets)

            st.subheader("Customer requests")
            st.dataframe(df, use_container_width=True)

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "⬇ Download support requests",
                data=csv_data,
                file_name="support_requests.csv",
                mime="text/csv"
            )
        else:
            st.info("No support requests have been submitted yet.")

    elif admin_password:
        st.info("Enter the correct admin password to continue.")

# ---------------- FOOTER ----------------

st.markdown("---")
st.markdown(
    "<center>💜 HelpMate AI · Smart Support. Simple Experience.</center>",
    unsafe_allow_html=True
)
