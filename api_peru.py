import requests
import os
from dotenv import load_dotenv

load_dotenv()

def consultar_dni(dni: str) -> dict:
    url = "https://apiperu.dev/api/dni"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.getenv('APIPERU_TOKEN')}"
    }
    try:
        res = requests.post(url, json={"dni": dni}, headers=headers, timeout=10)
        data = res.json()
        if data.get("success"):
            return data["data"]
        return None
    except Exception as e:
        print(f"Error API Peru: {e}")
        return None