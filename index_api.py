"""Tell Google's Indexing API about new article pages. Does nothing until the secret is set.

Google documents this API for JobPosting and BroadcastEvent pages only, so news URLs may be ignored.
"""
import json, os

ENDPOINT = "https://indexing.googleapis.com/v3/urlNotifications:publish"
SCOPE = "https://www.googleapis.com/auth/indexing"


def send(session, urls):
    for url in urls:
        reply = session.post(ENDPOINT, json={"url": url, "type": "URL_UPDATED"}, timeout=30)
        print(reply.status_code, url)
        if reply.status_code != 200:
            print(reply.text[:500])
            break  # wrong setup or quota used up: the rest would fail too


def main():
    key = os.environ.get("GOOGLE_SERVICE_ACCOUNT", "")
    if not key:
        print("GOOGLE_SERVICE_ACCOUNT secret set nahi hai, skip")
        return
    with open("new_urls.json", encoding="utf-8") as f:
        urls = json.load(f)
    if not urls:
        print("Koi naya URL nahi")
        return
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    credentials = service_account.Credentials.from_service_account_info(json.loads(key), scopes=[SCOPE])
    send(AuthorizedSession(credentials), urls)


if __name__ == "__main__":
    main()
