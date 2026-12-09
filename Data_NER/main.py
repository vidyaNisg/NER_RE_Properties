import ollama

response = ollama.chat(
    model="llama3.2",
    messages=[
        {
            "role": "user",
            "content": "Explain Named Entity Recognition in simple words."
        }
    ]
)

print(response["message"]["content"])