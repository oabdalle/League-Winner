import requests
import streamlit as st

from services.strategy_api import ask_strategy


def render_ask_leaguewinner() -> None:
    st.header("Ask LeagueWinner!")

    st.write(
        "Ask questions about fantasy basketball strategy, "
        "roster balancing, fantasy trades, drafting, and even punting."
    )

    question = st.text_area(
        "Your question",
        placeholder="Should I punt...",
        key="rag_question",
    )

    if st.button("Ask LeagueWinner", key="ask_rag", type="primary"):

        st.session_state.pop("rag_result", None)

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("Analyzing your question..."):
                try:
                    result = ask_strategy(question.strip())
                    st.session_state["rag_result"] = result

                except requests.RequestException as error:
                    st.error(f"Unable to connect to LeagueWinner: {error}")

                except (KeyError, ValueError) as error:
                    st.error(f"LeagueWinner returned an unexpected response: {error}")

    if "rag_result" in st.session_state:
        result = st.session_state["rag_result"]

        st.subheader("LeagueWinner Analysis")
        st.markdown(result["answer"])

        if result["has_context"] and result["sources"]:
            with st.expander("View Sources"):
                for source in result["sources"]:
                    st.write(f"**{source['title']}**")
                    st.caption(source["source"])

        elif not result["has_context"]:
            st.info(
                "This question is outside the strategy information "
                "currently available to LeagueWinner. Try asking about "
                "drafting, trades, category balance, percentages, or punting."
            )
