import base64
from email.message import EmailMessage
from googleapiclient.discovery import build

def create_gmail_service(creds):
    """Creates a Gmail service instance."""
    return build('gmail', 'v1', credentials=creds)

def send_summary_email(service, to_email, subject, body_text):
    """
    Creates and sends an email via Gmail API.
    """
    try:
        message = EmailMessage()
        
        # Check if text looks like HTML to set the proper subtype
        if "<html>" in body_text.lower() or "<br>" in body_text.lower() or "<b>" in body_text.lower() or "<p>" in body_text.lower() or "<h1>" in body_text.lower():
            message.set_content(body_text, subtype='html')
        else:
            message.set_content(body_text)
            
        message['To'] = to_email
        message['From'] = to_email # Enviándose a sí mismo
        message['Subject'] = subject
        
        # encoded message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        create_message = {
            'raw': encoded_message
        }
        
        # send message
        send_message = service.users().messages().send(
            userId="me", 
            body=create_message
        ).execute()

        print(f"Mensaje enviado correctamente: {send_message['id']}")
        return send_message
    except Exception as error:
        print(f"Ha ocurrido un error al enviar el email: {error}")
        send_message = None
        return send_message

if __name__ == "__main__":
    from auth import authenticate_gmail
    creds = authenticate_gmail()
    service = create_gmail_service(creds)
    send_summary_email(
        service, 
        to_email="ramon.a.jimenez.m@gmail.com", 
        subject="Test de Envio Gmail API", 
        body_text="Este es un correo de prueba."
    )
