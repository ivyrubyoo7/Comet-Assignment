import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from groq import Groq
from app.config import GROQ_API_KEY


client = Groq(api_key=GROQ_API_KEY)

models = client.models.list()

for model in models.data:
    print(model.id)