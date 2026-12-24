import streamlit as st
import pandas as pd
from db_manager import DatabaseManager
from analyzers import run_quality_checks

st.set_page_config(page_title="APP 7 DB Manager", layout="wide")
st.title("APP 7: Universal Database Manager")
st.caption("Local-first • Safety-first • MySQL / MariaDB / PostgreSQL")

db = DatabaseManager()

# Sidebar: connections
with st.sidebar:
    st.header("Connections")
    if st.button("Add New Connection"):
        st.session_state.show_add = True

    if st.session_state.get("show_add"):
        with st.form("add_conn"):
            name = st.text_input("Profile name")
            db_type = st.selectbox("Type", ["postgresql", "mysql", "mariadb"])
            host = st.text_input("Host", "localhost")
            port = st.number_input("Port", value=5432 if db_type=="postgresql" else 3306)
            database = st.text_input("Database")
            user = st.text_input("User")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Save Profile"):
                db.save_connection(name, db_type, host, port, database, user, password)
                st.success("Saved")
                st.session_state.show_add = False
                st.rerun()

    profiles = db.list_connections()
    selected = st.selectbox("Select profile", [""] + profiles)

if selected:
    engine = db.get_engine(selected)
    if engine:
        st.success(f"Connected to {selected}")

        tab1, tab2, tab3, tab4 = st.tabs(["Query", "Quality Checks", "Safe Changes", "Audit Log"])

        with tab1:
            sql = st.text_area("SQL (SELECT only recommended)", height=120)
            if st.button("Run Query") and sql.strip():
                try:
                    df = pd.read_sql(sql, engine)
                    st.dataframe(df)
                    st.download_button("Export CSV", df.to_csv(index=False), "export.csv")
                except Exception as e:
                    st.error(str(e))

        with tab2:
            table = st.text_input("Table name for checks")
            if st.button("Run Quality Checks") and table:
                results = run_quality_checks(engine, table)
                for title, df in results.items():
                    st.subheader(title)
                    st.dataframe(df)

        with tab3:
            st.warning("Always backup first. Changes require explicit confirmation.")
            change_sql = st.text_area("Change SQL (UPDATE/DELETE/INSERT)", height=100)
            confirm = st.checkbox("I have backed up and reviewed this change")
            if st.button("Execute Change") and change_sql and confirm:
                try:
                    with engine.begin() as conn:
                        conn.execute(change_sql)
                    db.log_action(selected, "EXECUTE", change_sql)
                    st.success("Change applied and logged")
                except Exception as e:
                    st.error(str(e))

        with tab4:
            log = db.get_audit_log()
            st.dataframe(log)
    else:
        st.error("Could not connect")
else:
    st.info("Select or create a connection profile in the sidebar.")
