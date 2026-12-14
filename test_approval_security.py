
import asyncio
from types import SimpleNamespace as S
from unittest.mock import AsyncMock, patch

from bot import approval_callback


class FakeQuery:
    def __init__(self):
        self.from_user = S(id=111)
        self.message = S(
            chat_id=-100123,
            message_id=500
        )
        self.data = "approve_no"
        self.answers = []
        self.buttons_removed = False

    async def answer(self, text=None, show_alert=False):
        self.answers.append({
            "text": text,
            "show_alert": show_alert
        })

    async def edit_message_reply_markup(self, reply_markup=None):
        self.buttons_removed = True


async def test_authorized_approval():

    context = S(user_data={
        "pending_graph": True,
        "pending_approval": {
            "user_id": 111,
            "chat_id": -100123,
            "message_id": 500
        }
    })

    query = FakeQuery()
    update = S(callback_query=query)

    with patch(
        "bot.resume_graph",
        new_callable=AsyncMock
    ) as mock_resume:

        await approval_callback(update, context)

        print("Callback response:", query.answers)
        print("Buttons removed:", query.buttons_removed)
        print("Pending approval cleared:",
              "pending_graph" not in context.user_data)
        print("Resume called:", mock_resume.called)

        if mock_resume.called:
            print("Resume arguments:", mock_resume.call_args)


asyncio.run(test_authorized_approval())
