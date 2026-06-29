import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("GOOGLE_API_KEY")

if key:
    print("Key loaded successfully")
    print("Starts with:", key[:10])
    print("Length:", len(key))
else:
    print("No API key found")