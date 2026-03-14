"""Google Drive authentication, upload, and sharing."""

import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/drive.file']

def get_token_path():
    """Get the path to the token file."""
    home = os.path.expanduser("~")
    app_dir = os.path.join(home, ".podcast_studio")
    os.makedirs(app_dir, exist_ok=True)
    return os.path.join(app_dir, 'token.json')


class GoogleDriveUploader:
    """Handles Google Drive API interactions."""

    def __init__(self, credentials_path="credentials.json"):
        self.credentials_path = credentials_path
        self.creds = None
        self.service = None

    def authenticate(self):
        """Authenticate with Google Drive, using saved token if available."""
        token_path = get_token_path()
        
        if os.path.exists(token_path):
            self.creds = Credentials.from_authorized_user_file(token_path, SCOPES)
            
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(f"Missing {self.credentials_path}. Please download from Google Cloud Console.")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
                
            # Save the credentials for the next run
            with open(token_path, 'w', encoding="utf-8") as token:
                token.write(self.creds.to_json())
                
        self.service = build('drive', 'v3', credentials=self.creds)
        return True

    def is_authenticated(self):
        return self.creds is not None and self.creds.valid

    def get_email(self):
        """Get the authenticated user's email if possible."""
        # This requires additional scopes to get user info, 
        # so we'll just return a generic status for now.
        if self.is_authenticated():
            return "Authenticated"
        return "Not Authenticated"

    def upload_and_share(self, filepath, share_email):
        """Upload a file to Drive and share it with the given email."""
        if not self.service:
            self.authenticate()

        filename = os.path.basename(filepath)
        
        file_metadata = {'name': filename}
        media = MediaFileUpload(filepath, mimetype='audio/mpeg', resumable=True)
        
        # Upload
        file = self.service.files().create(
            body=file_metadata, media_body=media, fields='id, webViewLink'
        ).execute()
        
        file_id = file.get('id')
        link = file.get('webViewLink')
        
        # Share
        if share_email:
            try:
                user_permission = {
                    'type': 'user',
                    'role': 'reader',
                    'emailAddress': share_email
                }
                self.service.permissions().create(
                    fileId=file_id,
                    body=user_permission,
                    fields='id',
                    sendNotificationEmail=True
                ).execute()
            except Exception as e:
                # If sharing fails, we still return the link
                return False, link, str(e)
                
        return True, link, None
