from langchain_groq import ChatGroq

from config import GROQ_API_KEY, GROQ_MODEL


def main():

    print(f"Testing model: {GROQ_MODEL}")

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
    )

    response = llm.invoke(
        "Reply with exactly: "
        "SmartSupport AI is now running on Groq!"
    )

    print("\nGroq Response:")
    print(response.content)

    print("\nModel:")
    print(response.response_metadata.get("model_name"))


if __name__ == "__main__":
    main()