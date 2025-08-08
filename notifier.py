import http.cookiejar
import urllib.request
import json
import time
import winsound
from urllib.error import URLError

sub = "funny"       # Which sub to check
delay = 12        # How often to check (in seconds)
user_agent = "reddit-new-post-notifier/1.0"  # Custom user agent
max_retries = 3  # Maximum number of retry attempts
retry_delay = 10  # Seconds to wait between retries

# Function defining what to do when there is a new post
def on_new_post(post_name, post_time_utc):
    print("New post!")
    print(post_name)
    winsound.PlaySound('./notification.wav', winsound.SND_FILENAME)

# Function to make the API request with retries
def make_request(opener, url, retries=max_retries):
    for attempt in range(retries):
        try:
            with opener.open(url, timeout=10) as response:
                return json.loads(response.read().decode('utf-8'))
        except URLError as e:
            if attempt < retries - 1:
                print(f"Connection failed (attempt {attempt + 1}/{retries}), retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                continue
            raise
    return None

### Main program ###
url = "https://www.reddit.com/r/"+sub+"/new.json?sort=new"
lastPost = 0

# Set up cookie jar and opener with proper headers
cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))
opener.addheaders = [('User-Agent', user_agent)]

while True:
    try:
        data = make_request(opener, url)
        if data:
            # Get the most recent post
            posts = data['data']['children']
            if posts:
                newest_post = posts[0]['data']
                post_time = int(newest_post['created_utc'])
                
                if post_time > lastPost:
                    lastPost = post_time
                    on_new_post(newest_post['title'], lastPost)
        else:
            print("Failed to get data from Reddit after multiple attempts")
            
    except Exception as e:
        print(f"Error occurred: {e}")
        print("Waiting before next attempt...")
        
    time.sleep(delay)