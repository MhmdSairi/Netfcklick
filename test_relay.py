import unittest
from unittest.mock import AsyncMock
from types import SimpleNamespace as Obj
import relay

class Tests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.bot=AsyncMock()
        self.ctx=Obj(bot=self.bot,bot_data={'owner':123})
        self.user=Obj(id=123,full_name='Rani',username='rani',is_bot=False)
        self.chat=Obj(type='private',id=123)
        self.msg=AsyncMock(message_id=31,has_protected_content=False)
        self.u=Obj(effective_user=self.user,effective_chat=self.chat,effective_message=self.msg,callback_query=None)

    async def test_profile(self):
        await relay.start(self.u,self.ctx)
        a=self.msg.reply_text.call_args
        for s in ['123','Rani','@rani']:
            self.assertIn(s,a.args[0])
        self.assertEqual(a.kwargs['reply_markup'].inline_keyboard[0][0].text,'Netflix')

    async def test_relay(self):
        self.u.callback_query=AsyncMock()
        self.bot.send_message.return_value=Obj(chat=Obj(id=456))
        await relay.netflix(self.u,self.ctx)
        self.bot.send_message.assert_awaited_once_with(chat_id='@skystoreautobot',text='/start')
        self.chat.id=456
        self.u.effective_user=Obj(id=456,is_bot=True)
        self.u.callback_query=None
        await relay.receive(self.u,self.ctx)
        self.bot.forward_message.assert_awaited_once_with(chat_id=123,from_chat_id=456,message_id=31)
        self.chat.id=789
        await relay.receive(self.u,self.ctx)
        self.bot.forward_message.assert_awaited_once()

    async def test_stop(self):
        self.ctx.bot_data['source']=456
        await relay.stop(self.u,self.ctx)
        self.assertNotIn('source',self.ctx.bot_data)

    async def test_denied(self):
        self.user.id=789
        self.u.callback_query=AsyncMock()
        await relay.netflix(self.u,self.ctx)
        self.bot.send_message.assert_not_awaited()

    async def test_fallback(self):
        self.u.callback_query=AsyncMock()
        self.bot.send_message.side_effect=relay.TelegramError('disabled')
        await relay.netflix(self.u,self.ctx)
        self.assertEqual(self.msg.reply_text.call_args.kwargs['reply_markup'].inline_keyboard[0][0].url,'https://t.me/skystoreautobot')

    async def test_app(self):
        app=relay.build('123:offline',123)
        self.assertEqual(app.bot_data['owner'],123)
