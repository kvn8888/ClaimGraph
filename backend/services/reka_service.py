"""Reka Vision — extract factual claims from charts/infographics.

SDK: pip install reka-api
Client: from reka.client import Reka
Response: response.responses[0].message (NOT .message.content)
Model: reka-flash (21B, good balance of speed + quality)
"""
import os
from reka.client import Reka
from reka import ChatMessage

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("REKA_API_KEY")
        if not api_key:
            return None
        _client = Reka(api_key=api_key)
    return _client


def extract_claims_from_image(image_url: str) -> str | None:
    """
    Use Reka Vision to read a chart/infographic and extract factual claims.
    Returns the model's text response (should contain JSON array of claims).
    """
    client = _get_client()
    if client is None:
        return None

    response = client.chat.create(
        model="reka-flash",
        messages=[
            ChatMessage(
                role="user",
                content=[
                    {"type": "image_url", "image_url": image_url},
                    {
                        "type": "text",
                        "text": """Analyze this image (chart, infographic, or data visualization).

Extract every specific factual claim this image makes. For each claim:
1. The exact numeric value or data point shown
2. The time period or date it refers to
3. The source attributed (if any)
4. Whether this is a primary data visualization or an interpretation

Return as JSON array:
[
  {
    "claim_text": "Inflation reached 3.2% in October 2025",
    "data_value": "3.2%",
    "time_period": "October 2025",
    "source_shown": "Bureau of Labor Statistics",
    "is_primary_data": true
  }
]

If this is not a data visualization (e.g., it's a photo or illustration),
return an empty array: []""",
                    },
                ],
            )
        ],
    )

    # Reka response format: response.responses[0].message
    return response.responses[0].message
