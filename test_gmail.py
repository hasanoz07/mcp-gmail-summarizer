import os.path
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Gmail API scope (sadece okuma izni)
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def authenticate_gmail():
    """Gmail API için authenticate ol"""
    creds = None
    
    # token.pickle varsa kullan
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # Credential yoksa veya geçersizse
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Token'ı kaydet
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    return creds

def test_gmail_connection():
    """Gmail bağlantısını test et"""
    creds = authenticate_gmail()
    service = build('gmail', 'v1', credentials=creds)
    
    # Profil bilgisini al
    profile = service.users().getProfile(userId='me').execute()
    print(f"✅ Bağlantı başarılı!")
    print(f"📧 Email: {profile['emailAddress']}")
    print(f"📊 Toplam mesaj sayısı: {profile['messagesTotal']}")

if __name__ == '__main__':
    test_gmail_connection()