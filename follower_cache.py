import json
import os
from dotenv import load_dotenv
from instagrapi import Client

load_dotenv()

cl = Client()

if os.path.exists("session.json"):
    cl.load_settings("session.json")
    cl.login(os.getenv("IG_USERNAME"), os.getenv("IG_PASSWORD"))
else:
    cl.login(os.getenv("IG_USERNAME"), os.getenv("IG_PASSWORD"))
    cl.dump_settings("session.json")

my_id = cl.user_id_from_username(os.getenv("IG_USERNAME"))
followers = cl.user_followers(my_id, amount=0)  # amount=0 pulls all

cache = {
    user.full_name.strip(): user.username
    for user in followers.values()
    if user.full_name
}

with open("followers_cache.json", "w") as f:
    json.dump(cache, f, indent=2)

print(f"Cached {len(cache)} followers.")
