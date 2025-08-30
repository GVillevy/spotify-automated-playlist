import requests
import urllib.parse
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
import base64
import json
import os

access_token = None
refresh_token = None

with open("./config.json", "r") as f:
    config = json.load(f)

CLIENT_ID = os.environ["CLIENT_ID"]
CLIENT_SECRET = os.environ["CLIENT_SECRET"]

REDIRECT_URI = "http://localhost:8888/callback"

SCOPE = (
    'user-read-playback-state '
    'user-modify-playback-state '
    'user-read-currently-playing '
    'playlist-read-private '
    'playlist-modify-private '
    'playlist-modify-public '
    'user-library-read'
)

# 1. Generate authorization URL
params = {
    'client_id': CLIENT_ID,
    'response_type': 'code',
    'redirect_uri': REDIRECT_URI,
    'scope': SCOPE
}
auth_url = 'https://accounts.spotify.com/authorize?' + urllib.parse.urlencode(params)

# 2. Start a simple server to catch the redirect
class AuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global access_token, refresh_token

        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        code = params.get('code', [None])[0]

        if code:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'Authorization successful. You can close this window.')

            # 3. Exchange code for token
            token_url = 'https://accounts.spotify.com/api/token'
            headers = {
                'Authorization': 'Basic ' + base64.b64encode(f'{CLIENT_ID}:{CLIENT_SECRET}'.encode()).decode(),
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            data = {
                'grant_type': 'authorization_code',
                'code': code,
                'redirect_uri': REDIRECT_URI
            }
            response = requests.post(token_url, headers=headers, data=data)
            token_info = response.json()

            print('\n✅ Access token:', token_info.get('access_token'))
            print('🔁 Refresh token:', token_info.get('refresh_token'))
            print('⏳ Expires in:', token_info.get('expires_in'), 'seconds')

            access_token = token_info.get('access_token')
            refresh_token = token_info.get('refresh_token')

            # stop server after receiving the code
            import threading
            threading.Thread(target=httpd.shutdown).start()

        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'Missing code in callback.')

# 4. Open browser and start server
print('Opening browser for Spotify authentication...')
webbrowser.open(auth_url)

httpd = HTTPServer(('localhost', 8888), AuthHandler)

httpd.serve_forever()
print("🎯 Token récupéré :", access_token)

json_token = {"token": access_token}


with open("./token.json", "w") as f:
    json.dump(json_token, f)