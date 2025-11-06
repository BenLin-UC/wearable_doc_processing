import requests
from typing import Dict, List, Optional
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class FieldwireClient:
    """Fieldwire API integration client"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.FIELDWIRE_API_KEY
        self.base_url = settings.FIELDWIRE_BASE_URL
        self.headers = {
            'Authorization': f'Token {self.api_key}',
            'Content-Type': 'application/json'
        }

    def create_task(
        self,
        project_id: str,
        name: str,
        description: str,
        assigned_to: Optional[str] = None,
        due_date: Optional[str] = None,
        priority: str = "normal",
        location: Optional[Dict] = None,
        photos: Optional[List[str]] = None
    ) -> Dict:
        """
        Create task in Fieldwire

        Args:
            project_id: Fieldwire project ID
            name: Task title
            description: Task description
            assigned_to: Assignee (user ID or email)
            due_date: Due date (YYYY-MM-DD)
            priority: low, normal, high
            location: {'latitude': float, 'longitude': float}
            photos: List of photo URLs to attach

        Returns:
            Created task object
        """
        payload = {
            'name': name,
            'description': description,
            'priority': priority,
            'status': 'open'
        }

        if assigned_to:
            payload['assigned_to'] = assigned_to

        if due_date:
            payload['due_date'] = due_date

        if location:
            payload['location'] = location

        try:
            response = requests.post(
                f"{self.base_url}/projects/{project_id}/tasks",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()

            task = response.json()
            logger.info(f"Created Fieldwire task: {task['id']} - {name}")

            # Attach photos if provided
            if photos:
                for photo_url in photos:
                    self._attach_photo_to_task(task['id'], photo_url)

            return task

        except requests.exceptions.RequestException as e:
            logger.error(f"Fieldwire task creation failed: {e}")
            raise

    def _attach_photo_to_task(self, task_id: str, photo_url: str):
        """Attach photo to Fieldwire task"""
        # Implementation depends on Fieldwire API specifics
        # May need to download photo and upload as multipart
        pass

    def get_projects(self) -> List[Dict]:
        """List all accessible Fieldwire projects"""
        try:
            response = requests.get(
                f"{self.base_url}/projects",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch Fieldwire projects: {e}")
            raise
