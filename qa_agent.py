from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv
import os

load_dotenv()

embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

chat_model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.2
)


def embed_texts(texts: list[str]) -> list[list[float]]:

    return embedding_model.embed_documents(texts)


def embed_query(question: str) -> list[float]:

    return embedding_model.embed_query(question)


def answer_question(question: str, contexts: list[str], sources: list[str]) -> str:
    """
    Takes the user's question + the relevant code chunks we found,
    and asks Gemini to write a helpful answer.
    """
    if not contexts:
        return "I couldn't find anything relevant in this repo to answer that question."

    context_block = "\n\n".join(
        f"--- From file: {sources[i]} ---\n{contexts[i]}"
        for i in range(len(contexts))
    )

    prompt = (
        "You are a helpful assistant that explains code and documentation from a GitHub repository.\n\n"
        "Use the following snippets to answer the question thoroughly. "
        "Be specific and detailed — quote relevant parts, explain what they mean, "
        "and summarize the actual content rather than just describing that it exists. "
        "If the answer isn't in the snippets, say you're not sure.\n\n"
        f"CONTEXT:\n{context_block}\n\n"
        f"QUESTION: {question}\n\n"
        "Detailed answer:"
    )

    response = chat_model.invoke(prompt)
    print("DEBUG - full response:", response)
    print("DEBUG - response.content:", repr(response.content))

    if not response.content:
        return "Gemini returned an empty response. This may be due to content filtering or an API issue."

    return response.content