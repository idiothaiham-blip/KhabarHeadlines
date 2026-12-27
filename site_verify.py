"""Let the service account prove it owns this site (Site Verification API, META tag method).

"token" runs before the build and saves the meta tag; "verify" runs after the deploy.
"""
import json, os, re, sys

SITE = {"type": "SITE", "identifier": "https://idiothaiham-blip.github.io/KhabarHeadlines/"}
API = "https://www.googleapis.com/siteVerification/v1/"
SCOPE = "https://www.googleapis.com/auth/siteverification"
FILE = "verify_meta.txt"


def token(session):
    reply = session.post(API + "token", json={"site": SITE, "verificationMethod": "META"}, timeout=30)
    print("token", reply.status_code)
    if reply.status_code != 200:
        print(reply.text[:500])
        return
    tag = reply.json().get("token", "")
    if re.fullmatch(r'<meta name="google-site-verification" content="[\w-]+"\s*/?>', tag):
        with open(FILE, "w", encoding="utf-8") as f:
            f.write(tag)
    else:
        print("Anjaan token format")


def verify(session):
    reply = session.post(API + "webResource?verificationMethod=META", json={"site": SITE}, timeout=30)
    print("verify", reply.status_code)
    print("Service account ab verified owner hai" if reply.status_code == 200 else reply.text[:500])


def main(step):
    key = os.environ.get("GOOGLE_SERVICE_ACCOUNT", "")
    if not key:
        print("GOOGLE_SERVICE_ACCOUNT secret set nahi hai, skip")
        return
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    info = json.loads(key)
    print("Account:", info.get("client_email"))
    credentials = service_account.Credentials.from_service_account_info(info, scopes=[SCOPE])
    {"token": token, "verify": verify}[step](AuthorizedSession(credentials))


if __name__ == "__main__":
    main(sys.argv[1])
