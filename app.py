
import streamlit as st
from pathlib import Path
import sqlite3

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit

from langchain_classic.agents import create_sql_agent
from langchain_classic.agents import AgentType

from sqlalchemy import create_engine, URL
from langchain_groq import ChatGroq


st.set_page_config(
    page_title="Chat with SQL DB",
    page_icon="🦜"
)
st.title("Chat With Your Database")

LOCAL_DB = "USE_LOCAL_DB"
MYSQL = "USE_MYSQL"

# Database selection
radio_opt = [
    "Use SQLite 3 Database - Local",
    "Connect to your SQL Database"
]

selected_opt = st.radio(
    label="Choose DB which you want to chat with",
    options=radio_opt
)

if selected_opt == radio_opt[1]:
    db_url = MYSQL

    mysql_host = st.sidebar.text_input("Provide MySQL Host")
    mysql_user = st.sidebar.text_input("MySQL User")
    mysql_password = st.sidebar.text_input(
        "MySQL Password", type="password"
    )
    mysql_db = st.sidebar.text_input("MySQL Database")

else:
    db_url = LOCAL_DB

# Groq API key
api_key = st.sidebar.text_input(
    label="Groq API Key",
    type="password"
)

if not api_key:
    st.warning("Please enter your Groq API key.")
    st.stop()

if db_url == MYSQL:
    if not all([mysql_host, mysql_user, mysql_password, mysql_db]):
        st.warning("Please provide all MySQL connection details(Go to Sidebar).")
        st.stop()

# LLM
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    api_key=api_key,
    temperature=0,
    max_tokens=800,
    streaming=True
)


# Database configuration
@st.cache_resource(ttl=7200)
def configure_db(
    db_uri,
    mysql_host=None,
    mysql_user=None,
    mysql_password=None,
    mysql_db=None
):

    if db_uri == LOCAL_DB:

        db_file_path = (
            Path(__file__).resolve().parent / "id.db"
        )

        if not db_file_path.exists():
            raise FileNotFoundError(
                f"Database not found: {db_file_path}"
            )

        creator = lambda: sqlite3.connect(
            f"{db_file_path.as_uri()}?mode=ro",
            uri=True
        )

        engine = create_engine(
            "sqlite:///",
            creator=creator
        )

        return SQLDatabase(engine)

    elif db_uri == MYSQL:

        connection_url = URL.create(
            drivername="mysql+mysqlconnector",
            username=mysql_user,
            password=mysql_password,
            host=mysql_host,
            database=mysql_db
        )

        engine = create_engine(connection_url)

        return SQLDatabase(engine)

    else:
        raise ValueError("Invalid database selection")


# Connect to database
try:

    if db_url == MYSQL:

        db = configure_db(
            db_url,
            mysql_host,
            mysql_user,
            mysql_password,
            mysql_db
        )

    else:
        db = configure_db(db_url)

    st.success("Database connected successfully!")

except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()


# SQL Database Toolkit
toolkit = SQLDatabaseToolkit(
    db=db,
    llm=llm
)

agent=create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True
)

if "messages" not in st.session_state:
    st.session_state["messages"]=[
        {
            "role":"assistant",
            "content":"How can I help you?"
        }
    ]
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query=st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state.messages.append({
        "role":"user",
        "content":user_query
    })
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing Database..."):
            response=agent.invoke({
                "input":user_query
            })
            st.session_state.messages.append({"role":"assistant","content":response["output"]})
            st.write(response["output"])
                   
