from groq import Groq

from app.config import GROQ_API_KEY


def test_groq_connection():
    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": "Reply with exactly: GROQ_OK"}
        ],
        temperature=0,
    )

    assert response.choices[0].message.content.strip() == "GROQ_OK"