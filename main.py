import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = os.environ.get("TOKEN")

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
        context.user_data["esperando"] = "nombre"
        await query.edit_message_text("👤 *Escribe nombres y apellidos completos:*\nEjemplo: Juan Perez Lopez", parse_mode="Markdown")
    elif data == "buscar_causa":
        context.user_data["esperando"] = "causa"
        await query.edit_message_text("📂 *Escribe el número de causa:*\nEjemplo: 09359-2024-01234", parse_mode="Markdown")
    elif data == "ver_historial":
        user_id = query.from_user.id
        h = historial.get(user_id, [])
        if not h:
            txt = "📜 Aún no tienes búsquedas.\n\nUsa el menú para buscar."
        else:
            txt = "📜 *Tu historial:*\n\n" + "\n".join([f"{i+1}. {x}" for i, x in enumerate(h[-10:])])
        await query.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Volver al menú", callback_data="menu")]]))
    elif data == "ayuda":
        txt = (
            "❓ *AYUDA - CausaFácil V2*\n\n"
            "1. Elige qué buscar en el menú\n"
            "2. Escribe el dato que te pide\n"
            "3. Te doy el link oficial de SATJE\n"
            "4. Entra al link y completa el CAPTCHA\n\n"
            "La Función Judicial pide CAPTCHA por seguridad, por eso el último paso lo haces tú."
        )
        await query.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Volver al menú", callback_data="menu")]]))
    elif data == "menu":
        await start(update, context)

async def mensaje_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.strip()
    esperando = context.user_data.get("esperando")
    user_id = update.effective_user.id

    if esperando == "cedula":
        if not validar_cedula(texto):
            await update.message.reply_text("❌ Cédula no válida. Intenta de nuevo con 10 dígitos.")
            return
        historial.setdefault(user_id, []).append(f"Cédula: {texto}")
        link = "https://consultas.funcionjudicial.gob.ec/informacionjudicial/public/informacion.jsf"
        await update.message.reply_text(
            f"✅ *Cédula válida: {texto}*\n\n"
            f"🔍 *Tu búsqueda está lista:*\n\n"
            f"1. Entra aquí 👉 {link}\n"
            f"2. Elige: *Por Cédula*\n"
            f"3. Escribe: `{texto}`\n"
            f"4. Resuelve el CAPTCHA y dale Buscar\n\n"
            f"Ahí te saldrán todas tus causas.",
            parse_mode="Markdown", reply_markup=menu_principal()
        )
        context.user_data.clear()

    elif esperando == "nombre":
        if len(texto) < 5:
            await update.message.reply_text("❌ Escribe el nombre completo, por favor.")
            return
        historial.setdefault(user_id, []).append(f"Nombre: {texto}")
        link = "https://consultas.funcionjudicial.gob.ec/informacionjudicial/public/informacion.jsf"
        await update.message.reply_text(
            f"👤 *Buscando por nombre: {texto}*\n\n"
            f"1. Entra aquí 👉 {link}\n"
            f"2. Elige: *Por Nombre*\n"
            f"3. Escribe: `{texto}`\n"
            f"4. Resuelve el CAPTCHA y dale Buscar",
            parse_mode="Markdown", reply_markup=menu_principal()
        )
        context.user_data.clear()

    elif esperando == "causa":
        historial.setdefault(user_id, []).append(f"Causa: {texto}")
        link = "https://consultas.funcionjudicial.gob.ec/informacionjudicial/public/informacion.jsf"
        await update.message.reply_text(
            f"📂 *Buscando causa: {texto}*\n\n"
            f"1. Entra aquí 👉 {link}\n"
            f"2. Elige: *Por Número de Causa*\n"
            f"3. Escribe: `{texto}`\n"
            f"4. Resuelve el CAPTCHA",
            parse_mode="Markdown", reply_markup=menu_principal()
        )
        context.user_data.clear()
    else:
        await update.message.reply_text("Usa /start para ver el menú 👇", reply_markup=menu_principal())

async def historial_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    h = historial.get(user_id, [])
    if not h:
        await update.message.reply_text("📜 Aún no tienes búsquedas.")
    else:
        await update.message.reply_text("📜 *Tu historial:*\n\n" + "\n".join(h), parse_mode="Markdown")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("historial", historial_cmd))
    app.add_handler(CallbackQueryHandler(boton_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje_handler))
    print("Bot V2 corriendo...")
    app.run_polling()

if __name__ == "__main__":
    main()
