import os.path
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

logging.basicConfig(level=logging.DEBUG)

# If modifying these scopes, delete the file token.json.
# We need read-only access to emails and the ability to send emails.
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]

def authenticate_gmail():
    """Shows basic usage of the Gmail API.
    Lists the user's Gmail labels.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("===================================================")
            print("LA PESTAÑA DEL NAVEGADOR NO SE ABRIRÁ AUTOMÁTICAMENTE.")
            print("Copia el enlace que aparece a continuación, pégalo en tu navegador,")
            print("y autoriza la aplicación. NO IMPORTA SI DA ERROR DE 'No se puede acceder'.")
            print("Solo copia y pega la URL a la que te redirige.")
            print("===================================================")
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
            auth_url, _ = flow.authorization_url(prompt='consent')
            print(f"\nENLACE DE AUTORIZACIÓN:\n{auth_url}\n")
            
            code = input("Pega aquí el código o la URL que te dio Google: ")
            print("Validando...")
            
            # Extract code if it's an url
            if 'code=' in code:
                import urllib.parse as urlparse
                parsed = urlparse.urlparse(code)
                code = urlparse.parse_qs(parsed.query)['code'][0]
                
            flow.fetch_token(code=code)
            creds = flow.credentials
        
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return creds

if __name__ == '__main__':
    creds = authenticate_gmail()
    if creds:
        print("Autenticación exitosa.")
