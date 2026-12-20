import os
import time
import logging
from telegram import InlineKeyboardButton as Button, InlineKeyboardMarkup as Keys
from telegram.error import TelegramError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters

TARGET = '@skystoreautobot'
DIRECT = Keys([[Button('Buka @skystoreautobot', url='https://t.me/skystoreautobot')]])


def owner(u, ctx):
    return (u.effective_chat and u.effective_chat.type == 'private'
            and u.effective_user and not u.effective_user.is_bot
            and u.effective_user.id == ctx.bot_data['owner'] == u.effective_chat.id)


async def start(u, ctx):
    if not owner(u, ctx):
        return
    user = u.effective_user
    handle = '@' + user.username if user.username else 'Tidak tersedia'
    await u.effective_message.reply_text(
        f'Profil Telegram\nNama: {user.full_name}\nUsername: {handle}\nID: {user.id}\n\n'
        'Netflix mengirim /start sebagai bot ke @skystoreautobot. /stop menghentikan penerusan.',
        reply_markup=Keys([[Button('Netflix', callback_data='netflix')]]))


async def netflix(u, ctx):
    q = u.callback_query
    if not owner(u, ctx):
        await q.answer('Khusus pemilik.', show_alert=True)
        return
    data = ctx.bot_data
    now = time.monotonic()
    if now < data.get('retry', 0):
        await q.answer('Tunggu beberapa detik.')
        return
    data['retry'] = now + 10
    await q.answer('Mengirim /start…')
    data.pop('source', None)
    try:
        sent = await ctx.bot.send_message(chat_id=TARGET, text='/start')
    except TelegramError:
        await u.effective_message.reply_text(
            'Pengiriman belum terkonfirmasi. Periksa koneksi dan mode Bot-to-Bot kedua bot. '
            'Jika dibuka langsung, balasan tetap di chat tujuan.', reply_markup=DIRECT)
        return
    data['source'] = sent.chat.id
    await u.effective_message.reply_text(
        '/start terkirim. Jika tidak ada balasan, buka bot langsung.', reply_markup=DIRECT)


async def receive(u, ctx):
    data = ctx.bot_data
    user, chat = u.effective_user, u.effective_chat
    if not (chat and chat.type == 'private' and user and user.is_bot
            and user.id == chat.id == data.get('source')):
        return
    msg = u.effective_message
    if msg.has_protected_content:
        await ctx.bot.send_message(data['owner'], 'Pesan dilindungi dan tidak diteruskan.')
        return
    try:
        await ctx.bot.forward_message(chat_id=data['owner'], from_chat_id=chat.id,
                                      message_id=msg.message_id)
    except TelegramError:
        await ctx.bot.send_message(data['owner'], 'Satu pesan gagal diteruskan.', reply_markup=DIRECT)


async def stop(u, ctx):
    if owner(u, ctx):
        ctx.bot_data.pop('source', None)
        await u.effective_message.reply_text('Penerusan dihentikan.')


def build(token, owner_id):
    app = Application.builder().token(token).concurrent_updates(False).build()
    app.bot_data['owner'] = owner_id
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('stop', stop))
    app.add_handler(CallbackQueryHandler(netflix, pattern='^netflix$'))
    app.add_handler(MessageHandler(filters.ChatType.PRIVATE, receive), group=1)
    return app


if __name__ == '__main__':
    logging.getLogger('httpx').setLevel(logging.WARNING)
    token = os.getenv('BOT_TOKEN', '').strip()
    uid = os.getenv('OWNER_ID', '').strip()
    if not token or not uid.isdecimal() or int(uid) <= 0:
        raise SystemExit('Atur BOT_TOKEN dan OWNER_ID sesuai README.md.')
    build(token, int(uid)).run_polling(allowed_updates=['message', 'edited_message', 'callback_query'])
