import streamlit as st
from github_loader import load_repo_and_chunk
from vector_store import VectorStore
from qa_agent import embed_texts, embed_query, answer_question

st.set_page_config(page_title="GitHub Repo Q&A Agent", page_icon="🤖")

st.title("🤖 GitHub Repo Q&A Agent")
st.write("Paste a public GitHub repo link")

if "repo_loaded" not in st.session_state:
    st.session_state.repo_loaded = False


repo_url = st.text_input("GitHub repo URL", placeholder="https://github.com/owner/repo")

if st.button("Load Repo"):
    if not repo_url:
        st.warning("Please paste a GitHub repo URL first.")
    else:
        with st.spinner("Fetching files from GitHub..."):
            chunks, sources = load_repo_and_chunk(repo_url)

        if not chunks:
            st.error("Couldn't find any code files in that repo. Check the URL and try again.")
        else:
            with st.spinner(f"Embedding {len(chunks)} chunks... this may take a minute"):
                vectors = embed_texts(chunks)

                store = VectorStore()
                store.clear()  # wipe any previous repo's data
                store.upsert(chunks, vectors, sources)

            st.session_state.repo_loaded = True
            st.success(f"Loaded {len(chunks)} chunks from {len(set(sources))} files!")


if st.session_state.repo_loaded:
    st.divider()
    question = st.text_input("Ask a question about this repo", placeholder="How does authentication work?")

    if st.button("Ask"):
        if not question:
            st.warning("Please type a question first.")
        else:
            with st.spinner("Searching code and thinking..."):
                query_vector = embed_query(question)

                store = VectorStore()
                found = store.search(query_vector, top_k=5)

                answer = answer_question(question, found["contexts"], found["sources"])

            st.markdown("### Answer")
            st.write(answer)

            with st.expander("Sources used"):
                for src in found["sources"]:
                    st.write(f"- {src}")