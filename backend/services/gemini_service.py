import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def _get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def verify_claim(claim, sources):

    evidence = "\n".join(
        [
            (source.get("title") or "") + "\n" + (source.get("body") or "")
            for source in sources
        ]
    )

    client = _get_gemini_client()
    if client is None:
        return {
            "verdict": "Unable to verify",
            "confidence": 0,
            "reason": "GEMINI_API_KEY is not configured."
        }


    prompt = f"""
You are a fact checking AI.

Claim:
{claim}


Evidence from internet:
{evidence}


Analyze the claim.

Return JSON only:

{{
"verdict":"True/False/Partially True",
"confidence":95,
"reason":"explanation"
}}

"""


    try:

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=prompt
        )


        return response.text


    except Exception as e:

        print("Gemini Error:",e)

        return {
            "verdict":"Unable to verify",
            "confidence":0,
            "reason":"AI service unavailable"
        }