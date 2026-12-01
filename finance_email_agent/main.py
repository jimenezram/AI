import os
import sys
import time
from auth import authenticate_gmail
from send_email import create_gmail_service, send_summary_email
from fetch_emails import get_recent_emails
from summarizer import setup_gemini, analyze_and_summarize, generate_newsletter

TARGET_EMAIL = "ramon.a.jimenez.m@gmail.com"
HOURS_TO_FETCH = 4

def main():
    print("1. Autenticando con la API de Gmail...")
    creds = authenticate_gmail()
    if not creds:
        print("Fallo en la autenticación de Gmail. Saliendo.")
        sys.exit(1)
        
    gmail_service = create_gmail_service(creds)
    
    print("2. Configurando la API de Gemini...")
    try:
        gemini_model = setup_gemini()
    except Exception as e:
        print(f"Error con Gemini API: {e}")
        print("¿Recordaste crear el archivo .env con tu GEMINI_API_KEY?")
        sys.exit(1)
        
    print(f"3. Buscando correos de las últimas {HOURS_TO_FETCH} horas...")
    recent_emails = get_recent_emails(gmail_service, hours=HOURS_TO_FETCH)
    
    if not recent_emails:
        print("No se encontraron correos para analizar.")
        sys.exit(0)
        
    print("4. Analizando correos y generando resúmenes...")
    finance_summaries = []
    
    for email in recent_emails:
        summary = analyze_and_summarize(gemini_model, email)
        
        # Safely print subjects with emojis in Windows console
        safe_subject = email['subject'].encode('ascii', 'ignore').decode('ascii')
        
        if summary:
            # Compilamos la info del correo que sí fue financiero
            finance_summaries.append({
                'sender': email['sender'],
                'subject': email['subject'],
                'summary': summary
            })
            print(f"  -> ¡Correo Financiero Detectado!: {safe_subject}")
        else:
            print(f"  -> Irrelevante: {safe_subject}")
            
        # Avoid hitting the 15 requests/minute free tier limit
        time.sleep(4)
            
    if not finance_summaries:
        print("No se encontró ningún correo relacionado a finanzas de entre los analizados.")
        sys.exit(0)
        
    print(f"5. Se encontraron {len(finance_summaries)} correos financieros. Redactando el Newsletter con IA...")
    
    html_newsletter = generate_newsletter(gemini_model, finance_summaries)
    
    print("6. Enviando reporte al correo...")
    send_summary_email(
        service=gmail_service,
        to_email=TARGET_EMAIL,
        subject="☕ Tu Morning Briefing: Finanzas e Inversiones",
        body_text=html_newsletter
    )
    
    print("====================")
    print("Proceso completado.")

if __name__ == "__main__":
    main()
