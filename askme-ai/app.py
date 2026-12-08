
import streamlit as st
import uuid

from datetime import datetime, timedelta, timezone

from llm import get_llm

from database import (
    init_db,
    create_chat,
    get_chats,
    update_chat_title,
    save_message,
    get_messages,
    delete_chat,
    get_deleted_chats,
    restore_chat,
    permanently_delete_chat,
    permanently_delete_expired_chats
)

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Ask Me AI",
    page_icon="🤖",
    layout="wide"
)


# ==================================================
# TIMESTAMP FORMATTING
# ==================================================

def format_timestamp(timestamp):

    if not timestamp:
        return ""

    # SQLite timestamps are stored in UTC.
    utc_time = datetime.strptime(
        timestamp,
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)

    # Convert UTC to Indian Standard Time.
    ist_time = utc_time.astimezone(
        timezone(timedelta(hours=5, minutes=30))
    )

    return ist_time.strftime("%d-%m-%Y, %I:%M %p")


def get_remaining_days(deleted_at):

    deleted_time = datetime.strptime(
        deleted_at,
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)

    expiry_time = deleted_time + timedelta(days=30)

    remaining = expiry_time - datetime.now(timezone.utc)

    if remaining.total_seconds() <= 0:
        return "Expires soon"

    days = remaining.days
    hours = remaining.seconds // 3600

    if days == 0:
        return f"Less than 1 day remaining ({hours} hours)"

    return f"{days} days remaining"


# ==================================================
# INITIALIZE DATABASE
# ==================================================

init_db()

# Automatically remove chats that have been in Trash
# for 30 days or longer.
permanently_delete_expired_chats()


# ==================================================
# SESSION STATE
# ==================================================

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if "pending_delete_id" not in st.session_state:
    st.session_state.pending_delete_id = None


# ==================================================
# CREATE NEW CHAT
# ==================================================

def create_new_chat():

    chat_id = str(uuid.uuid4())

    create_chat(chat_id)

    st.session_state.active_chat_id = chat_id

    st.rerun()


# ==================================================
# GET ACTIVE CHATS
# ==================================================

chats = get_chats()


# Create a chat if no active chats exist.
if not chats:

    chat_id = str(uuid.uuid4())

    create_chat(chat_id)

    st.session_state.active_chat_id = chat_id

    st.rerun()


# Select a valid active chat.
active_chat_ids = [
    chat["id"] for chat in chats
]

if st.session_state.active_chat_id not in active_chat_ids:

    st.session_state.active_chat_id = chats[0]["id"]


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🤖 Ask Me AI")

    st.button(
        "➕ New Chat",
        use_container_width=True,
        on_click=create_new_chat
    )

    st.divider()

    # ----------------------------------------------
    # RECENT CHATS
    # ----------------------------------------------

    st.subheader("💬 Recent Chats")

    for chat in chats:

        col1, col2 = st.columns([5, 1])

        with col1:

            if st.button(
                chat["title"],
                key=f"open_{chat['id']}",
                use_container_width=True
            ):

                st.session_state.active_chat_id = chat["id"]

                st.rerun()

            st.caption(
                f"Created: {format_timestamp(chat['created_at'])}"
            )

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{chat['id']}",
                help="Move to Recycle Bin"
            ):

                delete_chat(chat["id"])

                st.session_state.active_chat_id = None

                st.rerun()

    # ----------------------------------------------
    # RECYCLE BIN
    # ----------------------------------------------

    st.divider()

    with st.expander("🗑️ Recycle Bin"):

        deleted_chats = get_deleted_chats()

        if not deleted_chats:

            st.caption("Recycle Bin is empty.")

        else:

            for chat in deleted_chats:

                st.markdown(f"**{chat['title']}**")

                st.caption(
                    f"Deleted: {format_timestamp(chat['deleted_at'])}"
                )

                st.caption(
                    f"⏳ {get_remaining_days(chat['deleted_at'])}"
                )

                col1, col2 = st.columns(2)

                # ----------------------------------
                # RESTORE CHAT
                # ----------------------------------

                with col1:

                    if st.button(
                        "♻️ Restore",
                        key=f"restore_{chat['id']}",
                        use_container_width=True
                    ):

                        restore_chat(chat["id"])

                        st.rerun()

                # ----------------------------------
                # REQUEST PERMANENT DELETE
                # ----------------------------------

                with col2:

                    if st.button(
                        "❌ Delete",
                        key=f"permanent_{chat['id']}",
                        use_container_width=True
                    ):

                        st.session_state.pending_delete_id = chat["id"]

                        st.rerun()

                # ----------------------------------
                # CONFIRM PERMANENT DELETE
                # ----------------------------------

                if st.session_state.pending_delete_id == chat["id"]:

                    st.warning(
                        "Permanently delete this chat and all its messages?"
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        if st.button(
                            "Confirm",
                            key=f"confirm_{chat['id']}",
                            type="primary",
                            use_container_width=True
                        ):

                            permanently_delete_chat(chat["id"])

                            st.session_state.pending_delete_id = None

                            st.rerun()

                    with cancel_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_{chat['id']}",
                            use_container_width=True
                        ):

                            st.session_state.pending_delete_id = None

                            st.rerun()

                st.divider()


# ==================================================
# GET CURRENT CHAT
# ==================================================

active_chat_id = st.session_state.active_chat_id

current_chat = next(
    chat for chat in chats
    if chat["id"] == active_chat_id
)

messages = get_messages(active_chat_id)


# ==================================================
# MAIN CHAT INTERFACE
# ==================================================

st.title("Ask Me AI")

st.caption("Your personal AI assistant.")


# ==================================================
# WELCOME SCREEN
# ==================================================

if not messages:

    st.markdown(
        "### 👋 Hello! Welcome to Ask Me AI."
    )

    st.write(
        "Start a conversation by asking me anything!"
    )


# ==================================================
# DISPLAY CHAT HISTORY WITH TIMESTAMPS
# ==================================================

for message in messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        st.caption(
            format_timestamp(message["created_at"])
        )


# ==================================================
# CHAT INPUT
# ==================================================

query = st.chat_input("Ask me anything...")


if query:

    # ----------------------------------------------
    # SAVE USER MESSAGE
    # ----------------------------------------------

    save_message(
        active_chat_id,
        "user",
        query
    )

    # ----------------------------------------------
    # AUTOMATIC CHAT TITLE
    # ----------------------------------------------

    if current_chat["title"] == "New Chat":

        title = query[:45]

        update_chat_title(
            active_chat_id,
            title
        )

    # ----------------------------------------------
    # BUILD CONVERSATION HISTORY
    # ----------------------------------------------

    chat_history = [

        SystemMessage(
            content="You are a helpful AI assistant."
        )

    ]

    for message in messages:

        if message["role"] == "user":

            chat_history.append(
                HumanMessage(
                    content=message["content"]
                )
            )

        elif message["role"] == "assistant":

            chat_history.append(
                AIMessage(
                    content=message["content"]
                )
            )

    # Include the current question.
    chat_history.append(
        HumanMessage(content=query)
    )

    # ----------------------------------------------
    # DISPLAY USER MESSAGE
    # ----------------------------------------------

    with st.chat_message("user"):

        st.markdown(query)

        st.caption(
            format_timestamp(
                datetime.now(timezone.utc).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )
        )

    # ----------------------------------------------
    # GET AI RESPONSE
    # ----------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                llm = get_llm()

                response = llm.invoke(chat_history)

                answer = response.content

                st.markdown(answer)

                # Save assistant response.
                save_message(
                    active_chat_id,
                    "assistant",
                    answer
                )

                # Show response timestamp.
                st.caption(
                    format_timestamp(
                        datetime.now(timezone.utc).strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    )
                )

            except Exception as e:

                st.error(
                    f"Something went wrong: {e}"
                )
