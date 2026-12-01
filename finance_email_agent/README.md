# Daily Finance Email Summarizer

Este agente lee diariamente tus correos electrónicos, identifica los de finanzas/inversiones y te envía un resumen con la información clave usando la API de Gemini y Gmail.

## Requisitos Previos

Necesitas instalar Python en tu computadora. Puedes descargarlo e instalarlo desde [python.org](https://www.python.org/downloads/windows/). **Asegúrate de marcar la casilla "Add python.exe to PATH" durante la instalación.**

## Paso 1: Configurar el proyecto y entorno virtual

Abre **PowerShell** y ejecuta los siguientes comandos:

```powershell
cd c:\Users\ramon\OneDrive\Documentos\AI\finance_email_agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Paso 2: Configurar Google Cloud (Gmail API)

1. Ve a la [Consola de Google Cloud](https://console.cloud.google.com/).
2. Crea un nuevo proyecto.
3. En el menú, ve a "APIs & Services" > "Library" (Biblioteca).
4. Busca "Gmail API" y haz clic en "Enable" (Habilitar).
5. Ve a "OAuth consent screen" (Pantalla de consentimiento de OAuth). Elige "External" y rellena los datos básicos. En Scopes (Permisos), añade `.../auth/gmail.readonly` y `.../auth/gmail.send`. Añade tu correo como "Test User".
6. Ve a "Credentials" (Credenciales) > "Create Credentials" > "OAuth client ID".
7. Elige "Desktop app" como tipo de aplicación.
8. Descarga el archivo JSON y guárdalo en la carpeta de este proyecto (`c:\Users\ramon\OneDrive\Documentos\AI\finance_email_agent`) con el nombre EXACTO de `credentials.json`.

## Paso 3: Configurar Gemini API

1. Ve a Google AI Studio: [https://aistudio.google.com/](https://aistudio.google.com/)
2. Crea una API Key.
3. En la carpeta de este proyecto, copia el archivo `.env.example` y renómbralo a `.env`. (O crea un archivo llamado `.env`).
4. Abre el archivo `.env` y pega tu clave allí: `GEMINI_API_KEY=tu_clave_aqui`

## Paso 4: Primera Ejecución (Autorización)

Debes ejecutar el script manualmente la primera vez para darle permisos a la aplicación para leer tu correo.

En PowerShell (con el entorno activado):
```powershell
cd c:\Users\ramon\OneDrive\Documentos\AI\finance_email_agent
python main.py
```

Se abrirá una ventana en tu navegador pidiéndote que inicies sesión en tu cuenta de Google y otorgues los permisos. Al aceptar, se creará un archivo automático llamado `token.json` en la carpeta.

## Paso 5: Automatización en Windows

Para que esto corra automáticamente todos los días:

1. Abre el **Programador de tareas** de Windows (Task Scheduler).
2. Haz clic en **Crear tarea básica...**
3. Nombre: "Finance Email Agent".
4. Desencadenador: "Diariamente". Elige la hora (ej. 8:00 AM).
5. Acción: "Iniciar un programa".
6. Programa o script: Busca tu ejecutable de Python dentro del entorno virtual. La ruta exacta es: `C:\Users\ramon\OneDrive\Documentos\AI\finance_email_agent\venv\Scripts\python.exe`
7. Agregar argumentos: `main.py`
8. Iniciar en: `C:\Users\ramon\OneDrive\Documentos\AI\finance_email_agent\`
9. Guarda la tarea. ¡Listo!
