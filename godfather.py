"""ردود البوت على "ولدي" ومنشن البوت: ردود خاصة للعراب (رتبة العراب / بوستر السيرفر) وردود ثانية لغيره."""
import random
import time

import discord
from discord.ext import commands

GODFATHER_ROLE = "العراب"
TRIGGERS = ("ولدي", "ولدى", "يا ولدي")

FATHER = [
    "هلا بابا حبيبي كيفك 🫡",
    "هلا والله بابا، أبشر بعزك، وش تامرني؟",
    "حيّاك الله يا بابا، أنا ولدك وتحت أمرك.",
    "يا هلا بالعراب، السيرفر كله يتشرف فيك.",
    "لبيه يا بابا، قول وش تبي وأنا أنفّذ.",
    "هلا بابا، اشتقنالك والله، وينك من زمان؟",
    "أمرك مطاع يا كبير، ولدك حاضر.",
    "هلا بأبو الكل، تفضل يا بابا ارتاح وأنا أخدمك.",
    "يا هلا ويا مرحبا بالعراب، البيت بيتك.",
    "سم يا بابا، ولدك الوفي بين يديك.",
    "هلا بابا، أنا ما أرد على أحد إلا إذا انت موجود، عشانك بس.",
    "أبشر يا بابا، وش الأخبار؟ تبي ألعاب ولا أغاني؟",
    "هلا بالغالي، دايم أقول للشباب: بابا فوق راسي.",
    "تدلل يا بابا، كل شي عندي لك.",
    "الله يحييك يا بابا، نورت المكان كله.",
    "هلا بابا، لا تشيل هم شي، ولدك واقف لك.",
    "كيفك يا عراب؟ أخبارك؟ قلبي معك دايم.",
    "حبيبي بابا، كلمة منك وتنقلب الدنيا.",
    "ولدك هنا يا بابا، تامر أمر.",
    "هلا بابا، اليوم يومك وكل الأيام أيامك.",
]

OTHERS = [
    "نعم؟ لا تكلمني إلا إذا بابا موجود.",
    "لا تكلمني، أنا ما أرد إلا على بابا.",
    "وش تبي؟ ما عندي كلام معك، كلمني لما يجي بابا.",
    "انتظر بابا يجي وبعدين نتكلم.",
    "ما أتكلم مع أحد إلا بحضور بابا.",
    "اسأل بابا، أنا ما عندي صلاحية أرد عليك.",
    "نعم؟ لا تكلمني إلا إذا بابا موجود.",
    "كلامي كله مع بابا بس، وانت لا.",
    "مشغول، بابا ما جاء للحين وما راح أتكلم.",
    "لا تنادي علي بدون بابا، ما يصير.",
    "بابا هو اللي يتكلم معي، وانت اجلس مكانك.",
    "ما فيه رد لك، بابا غايب.",
]


def is_godfather(m) -> bool:
    return isinstance(m, discord.Member) and (
        any(r.name == GODFATHER_ROLE for r in m.roles) or m.premium_since is not None)


class Godfather(commands.Cog):
    def __init__(self, bot):
        self.bot, self.last = bot, {}

    @commands.Cog.listener()
    async def on_message(self, m: discord.Message):
        if m.author.bot or not m.guild or m.channel.id in getattr(self.bot, "sessions", {}):
            return
        mentioned = self.bot.user in m.mentions
        called = any(t in m.content for t in TRIGGERS)
        if not (mentioned or called):
            return
        now = time.monotonic()
        if now - self.last.get(m.author.id, 0) < 4:
            return
        self.last[m.author.id] = now
        text = random.choice(FATHER if is_godfather(m.author) else OTHERS)
        try:
            await m.reply(text, mention_author=False)
        except discord.HTTPException:
            pass


async def setup(bot):
    await bot.add_cog(Godfather(bot))
