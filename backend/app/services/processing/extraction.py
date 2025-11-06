import anthropic
from typing import Dict, List
import logging
import json
from datetime import datetime, timedelta
from app.config import settings

logger = logging.getLogger(__name__)


class ExtractionService:
    """Extract structured observations from transcripts using Claude"""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def extract_observations(
        self,
        transcript: str,
        date: str,
        project_name: str
    ) -> Dict:
        """
        Extract structured observations from transcript

        Args:
            transcript: Full day transcript text
            date: Date of observations (YYYY-MM-DD)
            project_name: Name of construction project

        Returns:
            Dict containing categorized observations
        """
        prompt = self._build_extraction_prompt(transcript, date, project_name)

        try:
            logger.info(f"Extracting observations from transcript ({len(transcript)} chars)")

            response = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=4096,
                temperature=0.3,  # Lower temperature for more consistent extraction
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Parse JSON response
            content = response.content[0].text

            # Strip markdown code blocks if present
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "").strip()

            observations = json.loads(content)

            logger.info(f"Extracted {len(observations.get('items', []))} observations")

            return observations

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response as JSON: {e}")
            logger.error(f"Response content: {content}")
            raise ValueError(f"Invalid JSON response from Claude: {e}")

        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            raise RuntimeError(f"Observation extraction failed: {e}")

    def _build_extraction_prompt(self, transcript: str, date: str, project_name: str) -> str:
        """Build extraction prompt for Claude"""

        # Calculate reference dates for relative date parsing
        obs_date = datetime.strptime(date, "%Y-%m-%d")
        tomorrow = (obs_date + timedelta(days=1)).strftime("%Y-%m-%d")
        friday = self._get_next_weekday(obs_date, 4).strftime("%Y-%m-%d")  # 4 = Friday

        return f"""
You are analyzing a construction site manager's voice notes from a daily site tour.

<context>
Project: {project_name}
Date: {date}
Tomorrow's date: {tomorrow}
Next Friday: {friday}
</context>

<transcript>
{transcript}
</transcript>

Extract structured information about observations mentioned. For EACH distinct observation:

1. TYPE: Classify as:
   - "task" - Work item completed or to be done
   - "issue" - Problem or blocker requiring attention
   - "action_item" - Follow-up commitment or decision
   - "safety_concern" - Hazard, PPE issue, or OSHA violation

2. CATEGORY: Subcategory such as:
   - quality, progress, schedule, budget, safety, equipment, material

3. LOCATION: Specific location on site
   - Prefer grid coordinates (e.g., "Grid B4")
   - Include room/area if mentioned (e.g., "Bathroom 3", "Level 2 North Wing")

4. DESCRIPTION: What was observed (1-2 sentences, clear and specific)

5. SEVERITY (for issues/safety_concerns only):
   - "critical" - Immediate action required, work stoppage
   - "high" - Impacts schedule or safety significantly
   - "medium" - Needs attention but not urgent
   - "low" - Minor inconvenience or cosmetic

6. ASSIGNED_TO: Person or trade responsible (if mentioned)
   - Examples: "plumber", "XYZ Electrical", "John Smith"

7. DUE_DATE: Deadline if mentioned
   - Convert relative dates: "by Friday" → "{friday}"
   - Convert relative dates: "tomorrow" → "{tomorrow}"
   - Format as ISO: YYYY-MM-DD

8. STATUS: Current status
   - "open", "in_progress", "completed", "blocked"

CONSTRUCTION-SPECIFIC RULES:
- Normalize grid references: "grid bee four" → "Grid B4"
- Normalize trade names: "sparky" → "electrician", "chippy" → "carpenter"
- Identify implied safety issues (exposed hazards, missing PPE, unsafe conditions)
- Recognize NZ construction terms and measurements (metres, square metres)
- Flag observations requiring human review if confidence low

OUTPUT FORMAT: JSON object with this structure:

{{
  "items": [
    {{
      "type": "issue",
      "category": "quality",
      "location": "Grid B4, Bathroom 3",
      "description": "Cracked tile on north wall near shower",
      "severity": "medium",
      "assigned_to": "Tile contractor",
      "due_date": "{friday}",
      "status": "open",
      "confidence": 0.92,
      "requires_review": false
    }},
    {{
      "type": "task",
      "category": "progress",
      "location": "Level 3 North Wing",
      "description": "Drywall installation completed in offices 301-310",
      "assigned_to": "XYZ Drywall",
      "status": "completed",
      "confidence": 0.95,
      "requires_review": false
    }}
  ],
  "summary": {{
    "total_observations": 2,
    "by_type": {{
      "task": 1,
      "issue": 1,
      "action_item": 0,
      "safety_concern": 0
    }},
    "requires_review_count": 0
  }}
}}

IMPORTANT:
- Output ONLY valid JSON, no other text
- Do not fabricate information not in transcript
- Set "requires_review": true if confidence < 0.7 or ambiguous
- Use "confidence" field (0.0-1.0) to indicate extraction certainty
"""

    @staticmethod
    def _get_next_weekday(start_date: datetime, target_weekday: int) -> datetime:
        """Get next occurrence of target weekday (0=Monday, 6=Sunday)"""
        days_ahead = target_weekday - start_date.weekday()
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        return start_date + timedelta(days=days_ahead)
