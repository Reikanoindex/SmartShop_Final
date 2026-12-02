import os
import requests

api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    print("API key missing. Set it in this terminal first.")
else:
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {
                        "role": "user",
                        "content": "Reply with: SmartShop AI connection works."
                    }
                ],
                "max_completion_tokens": 300,
            },
            timeout=30,
        )

        if response.ok:
            result = response.json()
            print(result["choices"][0]["message"]["content"])
        else:
            print("Connection failed. HTTP status:", response.status_code)

    except requests.RequestException:
        print("Could not connect. Check your internet and try again.")