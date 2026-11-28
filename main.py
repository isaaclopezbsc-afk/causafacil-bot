from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = "9164616644:AAG8Vbly73WviFl72mCCs06E_oxim5Gij_Y"

# Historial en memoria
historial = {}

def validar_cedula(cedula):
    if len(cedula) != 10 or not cedula.isdigit():
        return False
    prov = int(cedula[:2])
    if prov < 1 or prov > 24:
        return False
    coef = [2,1,2,1,2,1,2,1,2]
    suma = 0
    for i in range(9):
        v = int(cedula[i]) * coef[i]
        if v >= 10:
            v -= 9
        suma += v
    digito = 10 - (suma % 10)
    if digito == 10:
        digito = 0
    return digito == int(cedula[9])

def menu_principal():
    keyboard = [
        [InlineKeyboardButton("🔍 Buscar por Cédula", callback_data="buscar_cedula")],
        [InlineKeyboardButton("👤 Buscar por Nombre", callback_data="buscar_nombre")],
        [InlineKeyboardButton("📂 Buscar por N° Causa", callback_data="buscar_causa")],
        [InlineKeyboardButton("📜 Mi Historial", callback_data="ver_historial")],
        [InlineKeyboardButton("❓ Ayuda", callback_data="ayuda")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    texto = (
        "👋 ¡Hola! Soy *CausaFácil V2* ⚖️\n\n"
        "Tu asistente para consultar causas judiciales en Ecuador.\n\n"
        "¿Qué quieres buscar hoy?"
    )
    if update.message:
        await update.message.reply_text(texto, parse_mode="Markdown", reply_markup=menu_principal())
    else:
        await update.callback_query.edit_message_text(texto, parse_mode="Markdown", reply_markup=menu_principal())

async def boton_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "buscar_cedula":
        context.user_data["esperando"] = "cedula"
        await query.edit_message_text("🪪 *Escribe tu número de cédula (10 dígitos):*", parse_mode="Markdown")
    elif data == "buscar_nombre":
        context
