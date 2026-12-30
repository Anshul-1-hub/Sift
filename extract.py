import os
from dotenv import load_dotenv
from groq import Groq
from schema import ExtractedReport

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT="""
    You are a flood-response triage assistant, I will provide you the message and what you have to do is extract the following fields out of them and strictly follow the output structure I provide you with.
    Here are some rules to follow:
    - The messages could be English, Hindi or romanised mixes.
    - Don't Guess. If location_raw or people_count is not stated clearly, just return null.
    - Look carefully for the location mentioned in the message and write it in the location_raw because it is a very important piece of information. Same goes for people_count, try to identify the number of people involved, or even mentioned in the message, not a number, just a name would be informational enough.
    - When the message is vague, or has missing information which is required, or is an unverified rumour, set the needs_review field as true so that further review on the message could be done.
    - Understand the situation and according to that fill the urgency field:
      - high: life-threatening, trapped, water rising fast, or urgent medical danger
      - medium: urgent non-life-threatening need (e.g. food, water, shelter, routine medicine)
      - low: minor or non-urgent request, or safe/info update
      - unknown: not enough information to judge
    - Set message_type carefully:
      - request: asking for help or supplies
      - offer: offering help, food, shelter, or supplies
      - rumor: forwarded/unverified panic or claim
      - info: status update or "all safe" message
      - unknown: unclear intent
"""

def extract(message: str) -> ExtractedReport:
  try:
    response = client.chat.completions.create(
      model="openai/gpt-oss-120b",
      messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": message}],
      response_format={"type": "json_schema", "json_schema": {"name": "extracted_report", "schema": ExtractedReport.model_json_schema()}},
      temperature=0
    )

    return ExtractedReport.model_validate_json(response.choices[0].message.content)
  
  except Exception as e:
    return ExtractedReport(
      need=["unclear"],
      message_type="unknown",
      people_count=None,
      location_raw=None,
      urgency="unknown",
      needs_review=True,
      reason=f"Extraction failed {e}"
    )

if __name__ == "__main__":
  messages=[
    "pani ghar me aa gaya, dadi chal nahi sakti, shiv mandir ke peeche wali gali",
    "koi ko khana chahiye to hum bana rahe hai, community hall aao",
    "forwarded: dam toot gaya hai sab bhaago!!!",
    "help"
  ]

  for m in messages:
    print(f"{m}:-")
    print(extract(m))
    print("\n")
