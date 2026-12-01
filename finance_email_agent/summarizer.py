import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("No se encontró GEMINI_API_KEY en el archivo .env")
    
    genai.configure(api_key=api_key)
    # Using the flash model because it is fast and efficient for text summarization
    model = genai.GenerativeModel('gemini-2.5-flash')
    return model

def analyze_and_summarize(model, email_data):
    """
    Analyzes an email to see if it's finance-related, and if so, summarizes it.
    Returns None if not related to finance/investments.
    """
    prompt = f"""
    Eres un analista financiero experto. Analiza el siguiente correo electrónico.
    
    PRIMERO: Determina si el contenido principal del correo trata sobre:
    - Finanzas personales (bancos, tarjetas de crédito, gastos)
    - Inversiones (bolsa, criptomonedas, bienes raíces, fondos)
    - Economía, noticias del mercado, o tasas de interés.
    
    SI NO TRATA SOBRE ESTOS TEMAS:
    Responde exactamente con la palabra: IRRELEVANTE
    
    SI SÍ TRATA SOBRE ESTOS TEMAS:
    Escribe un resumen muy conciso sobre la información clave (fechas, montos, cambios porcentuales, decisiones a tomar).
    Asegúrate de que la respuesta esté en formato limpio y directo.
    
    --- CORREO ---
    De: {email_data['sender']}
    Asunto: {email_data['subject']}
    Fecha: {email_data['date']}
    
    Cuerpo: 
    {email_data['body']}
    """
    
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        if text.upper().startswith("IRRELEVANTE") or text.upper() == "IRRELEVANTE":
            return None
            
        return text
    except Exception as e:
        print(f"Error analizando correo con Gemini: {e}")
        return None

def generate_newsletter(model, financial_data_list):
    """
    Takes all individual summaries and writes a cohesive, natural, 
    and opinionated newsletter in HTML format.
    """
    
    compiled_data = ""
    for item in financial_data_list:
        compiled_data += f"- De: {item['sender']}\n- Asunto: {item['subject']}\n- Datos extraídos: {item['summary']}\n\n"
        
    prompt = f"""
    Eres mi asesor financiero de confianza e inteligencia artificial personal. Tu trabajo es leer un compilado de datos extraídos de mis correos electrónicos de las últimas 24 horas y escribirme un 'Newsletter Matutino' personalizado.
    
    Tus directrices:
    1. Usa un tono natural, amigable, súper conversacional pero profesional (como si hablaras conmigo en un café).
    2. Agrupa la información de manera lógica (Ej: Movimientos de mis cuentas, Noticias del mercado, Oportunidades, etc).
    3. OPINIÓN Y ACCIÓN: Además de resumir qué pasó, dame tu perspectiva. ¿Qué significan estas noticias? ¿Debería preocuparme por algo? ¿Hay alguna oportunidad de inversión o riesgo asimétrico a la vista? Dame un pequeño consejo o recordatorio.
    4. FORMATO: Tu respuesta DEBE ser en formato HTML válido. Usa etiquetas como <h1>, <h2>, <p>, <b>, <ul>, y usa algunos emojis 📈💰☕ para darle vida. Usa colores o estilos sutiles si quieres ayudar a la legibilidad.
    
    No incluyas etiquetas sueltas como ```html al principio. Sólo el contenido HTML directo.
    
    --- LOS DATOS DE HOY ---
    {compiled_data}
    """
    
    import time
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            # Limpiar posibles bloques markdown del llm
            text = response.text.replace("```html", "").replace("```", "").strip()
            return text
        except Exception as e:
            if '429' in str(e) or 'Quota' in str(e) or 'exhausted' in str(e).lower():
                print(f"Límite de cuota alcanzado. Reintentando en 15 segundos... (Intento {attempt+1}/{max_retries})")
                time.sleep(15)
            else:
                print(f"Error generando Newsletter: {e}")
                return "Hubo un error al generar el newsletter HTML."
                
    return "Hubo un error al generar el newsletter HTML por límite de cuotas de la API."

if __name__ == "__main__":
    # Test
    model = setup_gemini()
    test_email = {
        'sender': 'banco@gmail.com',
        'subject': 'Actualización tasas de interés CDI',
        'date': '2024-03-17',
        'body': 'Estimado cliente, las tasas de interés de los fondos CDI han subido al 11.5% anual debido a la política monetaria del banco central. Ajuste su portafolio si lo considera necesario. Saludos cordiales, Banco ABC.'
    }
    print("Resumen:")
    print(analyze_and_summarize(model, test_email))
