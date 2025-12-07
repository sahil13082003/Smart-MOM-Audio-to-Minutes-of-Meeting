import os
import json
from groq import Groq

def get_groq_client():
    """Get Groq client, initializing it lazily with the API key from environment."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")
    return Groq(api_key=api_key)

async def generate_mom_from_transcript(transcript: str, subject: str, date: str, time: str) -> dict:
    """
    Use GPT-4o to generate MOM from transcript.
    Returns dict with discussedPoints and actionItems.
    """
    print(f"[MOM_SERVICE] Starting MOM generation...")
    print(f"[MOM_SERVICE] Transcript length: {len(transcript)} characters")
    print(f"[MOM_SERVICE] Subject: {subject}, Date: {date}, Time: {time}")
    
    if not transcript or not transcript.strip():
        print(f"[MOM_SERVICE] ERROR: Empty transcript provided")
        raise Exception("Cannot generate MOM from empty transcript")
    
    prompt = f"""You are a meeting assistant. Analyze the following meeting transcript and extract:

1. DISCUSSED POINTS: A list of key topics discussed (as a JSON array of strings)
2. ACTION ITEMS: A list of action items with description, owner, and due date (as a JSON array of objects with keys: description, owner, dueDate)

Meeting Details:
- Subject: {subject}
- Date: {date}
- Time: {time}

Transcript:
{transcript}

Return ONLY a valid JSON object with this exact structure:
{{
  "discussedPoints": ["point1", "point2", ...],
  "actionItems": [
    {{"description": "task1", "owner": "person1", "dueDate": "YYYY-MM-DD"}},
    ...
  ]
}}

If no action items are found, return an empty array. If no discussed points, return an empty array.
"""

    try:
        print(f"[MOM_SERVICE] Getting Groq client...")
        client = get_groq_client()
        print(f"[MOM_SERVICE] Sending request to Llama...")
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a meeting assistant that extracts structured information from transcripts. Always return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        print(f"[MOM_SERVICE] Llama response received")
        content = response.choices[0].message.content.strip()
        print(f"[MOM_SERVICE] Raw response: {content[:200]}...")
        
        # Try to parse JSON from the response
        # Sometimes GPT wraps JSON in markdown code blocks
        if content.startswith("```"):
            print(f"[MOM_SERVICE] Removing markdown code block formatting")
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()
        
        print(f"[MOM_SERVICE] Parsing JSON response...")
        result = json.loads(content)
        print(f"[MOM_SERVICE] JSON parsed successfully")
        
        final_result = {
            "discussedPoints": result.get("discussedPoints", []),
            "actionItems": result.get("actionItems", [])
        }
        
        print(f"[MOM_SERVICE] Final result - Discussed points: {len(final_result['discussedPoints'])}, Action items: {len(final_result['actionItems'])}")
        print(f"[MOM_SERVICE] Discussed points: {final_result['discussedPoints']}")
        print(f"[MOM_SERVICE] Action items: {final_result['actionItems']}")
        
        return final_result
        
    except json.JSONDecodeError as e:
        print(f"[MOM_SERVICE] JSON parsing error: {str(e)}")
        print(f"[MOM_SERVICE] Content that failed to parse: {content}")
        raise Exception(f"Failed to parse GPT response as JSON: {str(e)}")
    except Exception as e:
        print(f"[MOM_SERVICE] ERROR: MOM generation failed: {str(e)}")
        import traceback
        print(f"[MOM_SERVICE] Full traceback: {traceback.format_exc()}")
        raise Exception(f"MOM generation failed: {str(e)}")

