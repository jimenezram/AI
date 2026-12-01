import base64
from datetime import datetime, timedelta
import re

def get_recent_emails(service, hours=24):
    """
    Searches for emails in the user's inbox from the last `hours` amount of time.
    """
    # Calculate timestamp in seconds
    past_time = int((datetime.now() - timedelta(hours=hours)).timestamp())
    query = f"newer:{past_time} in:inbox"
    
    try:
        results = service.users().messages().list(userId='me', q=query).execute()
        messages = results.get('messages', [])
        
        email_data = []
        if not messages:
            print(f"No se encontraron correos nuevos en las últimas {hours} horas.")
            return email_data
            
        print(f"Obteniendo metadatos de {len(messages)} correos...")
        for message in messages:
            msg = service.users().messages().get(userId='me', id=message['id'], format='full').execute()
            
            # Extract headers
            headers = msg['payload']['headers']
            subject = next((header['value'] for header in headers if header['name'].lower() == 'subject'), 'Sin asunto')
            sender = next((header['value'] for header in headers if header['name'].lower() == 'from'), 'Desconocido')
            date = next((header['value'] for header in headers if header['name'].lower() == 'date'), 'Fecha desconocida')
            
            # Extract body
            body = get_email_body(msg['payload'])
            
            email_data.append({
                'id': message['id'],
                'sender': sender,
                'subject': subject,
                'date': date,
                'body': clean_body(body)
            })
            
        return email_data
        
    except Exception as error:
        print(f"Error fetching emails: {error}")
        return []

def get_email_body(payload):
    """Extracts the email body from the payload."""
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data', '')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8')
            elif part['mimeType'] == 'text/html':
                # Prefer plain text, but take HTML if only available
                data = part['body'].get('data', '')
                if data:
                    html_content = base64.urlsafe_b64decode(data).decode('utf-8')
                    # Very basic HTML stripping
                    text_content = re.sub('<[^<]+?>', ' ', html_content)
                    return text_content
            elif 'parts' in part:
                # Nested parts
                return get_email_body(part)
    elif payload.get('body', {}).get('data'):
        # Usually occurs if email is single part plain text or html
        data = payload['body']['data']
        content = base64.urlsafe_b64decode(data).decode('utf-8')
        return content
        
    return "Contenido no legible."

def clean_body(text):
    """Cleans up repetitive spaces and newlines."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

if __name__ == "__main__":
    from auth import authenticate_gmail
    from send_email import create_gmail_service
    creds = authenticate_gmail()
    service = create_gmail_service(creds)
    emails = get_recent_emails(service, hours=24)
    print(f"Encontrados {len(emails)} correos.")
    if emails:
        print("Ejemplo del primer correo:")
        print(f"Asunto: {emails[0]['subject']}")
        print(f"Remitente: {emails[0]['sender']}")
        print(f"Cuerpo truncado: {emails[0]['body'][:200]}...")
