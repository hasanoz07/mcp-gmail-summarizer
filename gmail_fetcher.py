import os.path
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import mimetypes
import base64
import os


# Tam yolları belirle
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_FILE = os.path.join(SCRIPT_DIR, 'credentials.json')
TOKEN_FILE = os.path.join(SCRIPT_DIR, 'token.pickle')

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]
def authenticate_gmail():
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    
    return creds

def send_email_with_attachment(to_email, subject, body, attachment_path=None):
    """
    Mail gönder (opsiyonel ek dosya ile)
    Args:
        to_email: Alıcı mail adresi
        subject: Mail konusu
        body: Mail içeriği
        attachment_path: Ek dosya yolu (opsiyonel)
    """
    creds = authenticate_gmail()
    service = build('gmail', 'v1', credentials=creds)
    
    # MIME mesajı oluştur
    message = MIMEMultipart()
    message['to'] = to_email
    message['subject'] = subject
    
    # Body ekle
    message.attach(MIMEText(body, 'plain'))
    
    # Ek dosya varsa ekle
    if attachment_path and os.path.exists(attachment_path):
        # Dosya tipini otomatik algıla
        content_type, encoding = mimetypes.guess_type(attachment_path)
        
        if content_type is None or encoding is not None:
            content_type = 'application/octet-stream'
        
        main_type, sub_type = content_type.split('/', 1)
        
        with open(attachment_path, 'rb') as fp:
            attachment = MIMEBase(main_type, sub_type)
            attachment.set_payload(fp.read())
        
        encoders.encode_base64(attachment)
        
        # Dosya adını al
        filename = os.path.basename(attachment_path)
        attachment.add_header('Content-Disposition', 'attachment', filename=filename)
        message.attach(attachment)
    
    # Base64 encode et
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
    
    # Gönder
    try:
        sent_message = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()
        
        print(f"✅ Mail gönderildi! Message ID: {sent_message['id']}")
        return {
            'success': True,
            'message_id': sent_message['id'],
            'to': to_email,
            'subject': subject
        }
    except Exception as e:
        print(f"❌ Mail gönderilemedi: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }




def get_emails_from_sender(sender_email, max_results=10):
    """Belirli bir gönderenden mailleri çek"""
    creds = authenticate_gmail()
    service = build('gmail', 'v1', credentials=creds)
    
    # Query: Belirli gönderenden gelen mailler
    query = f'from:{sender_email}'
    
    # Mail listesini al
    results = service.users().messages().list(
        userId='me', 
        q=query,
        maxResults=max_results
    ).execute()
    
    messages = results.get('messages', [])
    
    if not messages:
        print(f"❌ {sender_email} adresinden mail bulunamadı.")
        return []
    
    print(f"✅ {len(messages)} mail bulundu!")
    
    emails = []
    for message in messages:
        # Her mailin detayını al
        msg = service.users().messages().get(
            userId='me', 
            id=message['id'],
            format='full'
        ).execute()
        
        # Subject'i bul
        subject = ''
        for header in msg['payload']['headers']:
            if header['name'] == 'Subject':
                subject = header['value']
                break
        
        # Body'yi bul
        body = ''
        if 'parts' in msg['payload']:
            for part in msg['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    body = base64.urlsafe_b64decode(
                        part['body']['data']
                    ).decode('utf-8')
                    break
        elif 'body' in msg['payload']:
            body = base64.urlsafe_b64decode(
                msg['payload']['body']['data']
            ).decode('utf-8')
        
        emails.append({
            'subject': subject,
            'body': body,
            'snippet': msg['snippet']
        })
        
        print(f"\n📧 Konu: {subject}")
        print(f"📝 Özet: {msg['snippet'][:100]}...")
    
    return emails

if __name__ == '__main__':
    # Test et
    emails = get_emails_from_sender('makuobis@mehmetakif.edu.tr', max_results=5)
    print(f"\n✅ Toplam {len(emails)} mail çekildi.")