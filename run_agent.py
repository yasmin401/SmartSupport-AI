from langchain_core.messages import HumanMessage

from agents.graph import graph


# Local development identity only
DEMO_CUSTOMER_ID = 5  # Replace with the ID from Supabase

def extract_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text", ""))

        return "\n".join(text_parts)

    return str(content)


def main():

    messages = []

    print("\n===== SmartSupport AI =====")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        messages.append(
            HumanMessage(content=user_input)
        )

        previous_count = len(messages)

        # Run Graph
        result = graph.invoke({
            "messages": messages,
            "customer_id": DEMO_CUSTOMER_ID
        })

        # Display Tool Execution
        new_messages = result["messages"][previous_count:]

        for message in new_messages:

            if getattr(message, "tool_calls", None):

                for call in message.tool_calls:
                    print(f"\n[Tool Called: {call['name']}]")

            elif getattr(message, "type", None) == "tool":

                print(f"[Tool Executed: {message.name}]")

        # Update History
        messages = result["messages"]

        # Display Final Response
        ai_response = messages[-1]

        print("\nSmartSupport AI:")
        print(extract_text(ai_response.content))
        print()


if __name__ == "__main__":
    main()