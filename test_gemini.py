from langchain_google_genai import ChatGoogleGenerativeAI

from config import GOOGLE_API_KEY, GEMINI_MODEL


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    api_key=GOOGLE_API_KEY,
    use_interactions_api=True,
    thinking_level="low",
)

# Send a test message
response = llm.invoke(
    "Reply with exactly: SmartSupport AI is connected!"
)

# Print response
print("Gemini Response:")
print(response.content)

print("\nModel Information:")
print(response.response_metadata.get("model_name"))