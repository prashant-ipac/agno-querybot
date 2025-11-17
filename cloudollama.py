import requests

url = "https://moveably-aerobiologic-stephanie.ngrok-free.dev/api/generate"
data = {
    "model": "mistral:7b",
    "prompt": "Hello from my local machine!"
}

response = requests.post(url, json=data)
print(response.text)