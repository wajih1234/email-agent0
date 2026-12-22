import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

CATEGORIES = ["urgent", "reponse_necessaire", "réunion", "newsletter", "ignorer"]


def classify_email(sender, subject, body):
    prompt = (
        "Classe cet email dans UNE seule de ces catégories : "
        + ", ".join(CATEGORIES)
        + ". Réponds uniquement avec le nom de la catégorie.\n\n"
        f"Expéditeur : {sender}\nSujet : {subject}\nContenu : {body}"
    )
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        max_tokens=20,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    print(classify_email("Prof Paul", "", "Peut-on se voir jeudi à 10h ?"))