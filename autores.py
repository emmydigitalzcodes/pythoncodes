from google import genai
API_KEY =  "AIzaSyBxo6FXq5bGe7LPNDfas9ALI-2mnVkLG18"

client = genai.Client(api_key=API_KEY)

while True:
    userInput = input("You: ")
    if userInput.lower() == "exit":
        print("Ai Chatbot: Goodbye!")
        break
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents = userInput
    )
    print(f"\nAI Chatbot: {response.text}")
