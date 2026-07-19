import json
import httpx
import sys

def main():
    try:
        with open('telegram_config.json', 'r') as f:
            config = json.load(f)
            token = config.get('token')
    except Exception as e:
        print(f"Error loading config: {e}")
        return

    if not token:
        print("Token not found in config.")
        return

    if len(sys.argv) > 1:
        lambda_url = sys.argv[1].strip()
    else:
        print("Please enter your AWS Lambda Function URL:")
        lambda_url = input("> ").strip()

    if not lambda_url.startswith("https://"):
        print("URL must start with https://")
        return

    api_url = f"https://api.telegram.org/bot{token}/setWebhook"
    response = httpx.post(api_url, data={"url": lambda_url})
    
    if response.status_code == 200:
        print("Webhook set successfully!")
        print(response.json())
    else:
        print(f"Failed to set webhook: {response.status_code}")
        print(response.text)

if __name__ == '__main__':
    main()
