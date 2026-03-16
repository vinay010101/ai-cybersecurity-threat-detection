import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import IsolationForest


st.set_page_config(layout="wide")


# ---------- SESSION ----------

if "login" not in st.session_state:
    st.session_state.login = False

if "history" not in st.session_state:
    st.session_state.history = []


# ---------- LOGIN ----------

def login_page():

    st.markdown(
        "<h1 style='text-align:center'>AI Cybersecurity Threat Detection System</h1>",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns([1, 2, 1])

    with c2:

        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")

        if st.button("Login"):

            if user == "admin" and pwd == "1234":
                st.session_state.login = True
            else:
                st.error("Wrong login")


if not st.session_state.login:
    login_page()
    st.stop()


# ---------- MENU ----------

menu = st.sidebar.selectbox(
    "Menu",
    ["Dashboard", "Detection", "History"]
)

st.title("Cybersecurity Monitoring Panel")


# ---------- DASHBOARD ----------

if menu == "Dashboard":

    st.subheader("System Dashboard")

    total_runs = len(st.session_state.history)

    total_threats = sum(
        [x["threat"] for x in st.session_state.history]
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Runs", total_runs)
    c2.metric("Threats", total_threats)
    c3.metric("Status", "Active")


# ---------- DETECTION ----------

if menu == "Detection":

    files = st.file_uploader(
        "Upload Log CSV",
        type=["csv"],
        accept_multiple_files=True
    )

    if files:

        for file in files:

            st.subheader(file.name)

            df = pd.read_csv(file)

            st.dataframe(df)

            X = df.select_dtypes(
                include=[np.number]
            )

            model = IsolationForest(
                contamination=0.2
            )

            model.fit(X)

            df["Threat"] = model.predict(X)

            df["Threat"] = df["Threat"].map(
                {1: "Safe", -1: "Threat"}
            )

            threat = (
                df["Threat"] == "Threat"
            ).sum()

            safe = (
                df["Threat"] == "Safe"
            ).sum()

            total = len(df)

            score = int(
                (threat / total) * 100
            )

            # ---------- LEVEL ----------

            if score < 20:
                level = "Low"
            elif score < 50:
                level = "Medium"
            else:
                level = "High"


            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Total", total)
            c2.metric("Threat", threat)
            c3.metric("Score", str(score) + "%")
            c4.metric("Level", level)


            if level == "High":
                st.error("High Threat")
            elif level == "Medium":
                st.warning("Medium Threat")
            else:
                st.success("Low Threat")


            fig = plt.figure()

            plt.bar(
                ["Safe", "Threat"],
                [safe, threat]
            )

            st.pyplot(fig)


            # save history

            st.session_state.history.append(
                {
                    "file": file.name,
                    "threat": threat,
                    "score": score,
                    "level": level,
                }
            )


            csv = df.to_csv(index=False)

            st.download_button(
                "Download Report",
                csv,
                file.name,
                "text/csv",
            )


# ---------- HISTORY ----------

if menu == "History":

    st.subheader("Previous Runs")

    if st.session_state.history:

        h = pd.DataFrame(
            st.session_state.history
        )

        st.dataframe(h)

    else:

        st.info("No history")