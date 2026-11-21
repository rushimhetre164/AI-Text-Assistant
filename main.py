import requests

ollama_url = "http://localhost:11434/api/chat"


# ==========================================
# NORMAL AI RESPONSE
# ==========================================

def get_ai_response(history):

    payload = {
        "model": "qwen3.5:4b",
        "messages": history,
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "num_predict": 300
        }
    }

    try:
        response = requests.post(
            ollama_url,
            json=payload,
            timeout=180
        )

        response.raise_for_status()
        data = response.json()

        return data.get("message", {}).get("content", "")

    except requests.exceptions.Timeout:
        print("Ollama response timed out.")
        return None

    except requests.exceptions.ConnectionError:
        print("Cannot connect to Ollama. Check whether it is running.")
        return None

    except requests.exceptions.RequestException as e:
        print(f"API error: {e}")
        return None


# ==========================================
# CONVERSATION SUMMARIZATION
# ==========================================

def summarize_conversation(history, previous_summary):

    summary_prompt = (
        "Update the conversation summary for future context.\n"
        "Combine the previous summary with the new messages.\n"
        "Preserve important facts, user goals, preferences, decisions, "
        "ongoing tasks, and unresolved questions.\n"
        "Be concise and do not invent information.\n\n"
        f"Previous summary:\n{previous_summary}\n\n"
        "New conversation messages:\n"
    )

    for message in history:

        role = message["role"]
        content = message["content"]

        summary_prompt += f"{role.capitalize()}: {content}\n"

    summary_request = [
        {
            "role": "user",
            "content": summary_prompt
        }
    ]

    return get_ai_response(summary_request)


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    chat_history = []
    conversation_summary = ""

    MAX_HISTORY_MESSAGES = 10

    print("\n=================================")
    print("       AI TEXT ASSISTANT")
    print("=================================")
    print("Chatbot initialized! Ask me anything.")
    print("Type 'exit' to quit.")
    print("Type 'clear' to clear conversation history.")

    while True:

        user_input = input("\nYou: ").strip()

        # Handle empty input
        if not user_input:
            print("Please enter a question.")
            continue

        # Exit
        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        # Clear both memories
        if user_input.lower() == "clear":

            chat_history.clear()
            conversation_summary = ""

            print("Conversation history cleared!")
            print("Conversation summary cleared!")

            continue

        # ==========================================
        # MEMORY MANAGEMENT
        # ==========================================

        print("\nHistory before summarizing:", len(chat_history))

        if len(chat_history) >= MAX_HISTORY_MESSAGES:

            # Select the oldest two messages
            oldest_messages = chat_history[:2]

            print("Summarizing oldest messages...")

            # Generate updated summary
            new_summary = summarize_conversation(
                oldest_messages,
                conversation_summary
            )

            # Update and remove messages only if successful
            if new_summary and new_summary.strip():

                conversation_summary = new_summary.strip()

                del chat_history[:2]

                print("Conversation summary updated successfully!")

            else:

                print("Summarization failed.")
                print("Old messages will be retained.")

        print("History after summarizing:", len(chat_history))

        # ==========================================
        # ADD USER MESSAGE
        # ==========================================

        chat_history.append({
            "role": "user",
            "content": user_input
        })

        # ==========================================
        # BUILD REQUEST HISTORY
        # ==========================================

        request_history = []

        # System message contains summarized memory
        system_prompt = (
            "You are a helpful AI assistant.\n"
            "Use the following conversation summary as context "
            "when answering the user.\n\n"
            f"Conversation summary:\n{conversation_summary}"
        )

        request_history.append({
            "role": "system",
            "content": system_prompt
        })

        # Add recent original messages
        request_history.extend(chat_history)

        # ==========================================
        # GET AI RESPONSE
        # ==========================================

        answer = get_ai_response(request_history)

        if answer and answer.strip():

            chat_history.append({
                "role": "assistant",
                "content": answer
            })

            print("\nAI:", answer)
            print("Current history size:", len(chat_history))

        else:

            # Remove the latest user message if response failed
            chat_history.pop()

            print("AI could not generate a response. Please try again.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()