import httpx
import json
from typing import Dict, Any
import os

DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
PUBSUB_NAME = "pubsub"

class DaprClient:
    def __init__(self):
        self.base_url = f"http://localhost:{DAPR_HTTP_PORT}"
    
    async def publish_event(self, topic: str, data: Dict[str, Any]):
        """Publish event to Dapr pub/sub"""
        url = f"{self.base_url}/v1.0/publish/{PUBSUB_NAME}/{topic}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=data)
                response.raise_for_status()
                return True
            except Exception as e:
                print(f"Error publishing event: {e}")
                return False
    
    async def get_state(self, store_name: str, key: str):
        """Get state from Dapr state store"""
        url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                if response.status_code == 200:
                    return response.json()
                return None
            except Exception as e:
                print(f"Error getting state: {e}")
                return None
    
    async def save_state(self, store_name: str, key: str, value: Any):
        """Save state to Dapr state store"""
        url = f"{self.base_url}/v1.0/state/{store_name}"
        data = [{
            "key": key,
            "value": value
        }]
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=data)
                response.raise_for_status()
                return True
            except Exception as e:
                print(f"Error saving state: {e}")
                return False
    
    async def invoke_service(self, app_id: str, method: str, data: Dict[str, Any] = None):
        """Invoke another service via Dapr"""
        url = f"{self.base_url}/v1.0/invoke/{app_id}/method/{method}"
        async with httpx.AsyncClient() as client:
            try:
                if data:
                    response = await client.post(url, json=data)
                else:
                    response = await client.get(url)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Error invoking service: {e}")
                return None

dapr_client = DaprClient()
