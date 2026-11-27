import os, re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

def validar_cedula(cedula):
    if not re.match(r'^\d{10}$', cedula):
        return False
    prov = int(cedula[:2])
    if prov < 1 or prov > 24:
        return False
    coef = [2,1,2,1,2,1,2,1,2]
    total = 0
    for i in range(9):
        v = int(cedula[i]) * coef[i]
        if v >= 10:
            v -= 9
        total += v
    digito = (10 - (total % 10)) % 10
    return digito == int(cedula[9])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Bienvenido a *CausaFácil*\n\n"
        "Envíame tu número de cédula (10 dígitos) y te consulto tus causas en la Función Judicial.\n\n"
        "Ejemplo: `0923456789`",
        parse_mode="Markdown"
    )

async def consultar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.strip()
    if not re.match(r'^\d{10}$', texto):
        await update.message.reply_text("⚠️ Envíame solo tu cédula de 10 dígitos, sin guiones ni espacios.")
        return
    if not validar_cedula(texto):
        await update.message.reply_text("❌ Esa cédula no parece válida. Revisa y vuelve a enviarla.")
        return
    await update.message.reply_text(f"🔍 Consultando causas para {texto}...\n\n⏳ Un momento...")
    # Enlace oficial para verificación
    link = "https://consultas.funcionjudicial.gob.ec/informacionjudicial/public/js/causas.jsf"
    await update.message.reply_text(
        f"✅ Cédula válida: `{texto}`\n\n"
        "En esta versión 1 el bot valida tu cédula y te deja el enlace oficial para ver el detalle completo:\n"
        f"🔗 {link}\n\n"
        "En la versión 2 conectamos el buscador automático de causas.",
        parse_mode="Markdown"
    )

def main():
    token = os.getenv("BOT_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, consultar))
    print("Bot encendido...")
    app.run_polling()

if __name__ == "__main__":
    main()
