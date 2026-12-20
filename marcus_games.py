"""
MARCUS GAMES - Discord.py 2.x
ملف ألعاب مستقل يمكن تحميله كـ Cog داخل بوت Discord.
الإضافة:
    await bot.load_extension("marcus_games")
"""

from __future__ import annotations

import random
import re
import asyncio
from dataclasses import dataclass, field
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands


# ----------------------------- بيانات جاهزة -----------------------------

WORD_BANK = [
    ("مايكل جاكسون", ["مغني", "رقص", "بوب", "قفاز", "moonwalk"]),
    ("دونالد ترامب", ["أمريكا", "رئيس", "انتخابات", "برتقالي", "بيت أبيض"]),
    ("البيك", ["مطعم", "دجاج", "ثوم", "بروست", "طابور"]),
    ("دريك", ["رابر", "كندا", "أغاني", "راب", "ألبوم"]),
    ("ياسر الدوسري", ["إمام", "قرآن", "الحرم", "صلاة", "تلاوة"]),
    ("ون بيس", ["لوفي", "قراصنة", "كنز", "جراند لاين", "طاقم"]),
    ("نواف ماركوس", ["تيك توك", "بث", "ماركوس", "أنمي", "ڤاكس"]),
    ("البحر", ["ماء", "موج", "سمك", "شاطئ", "غرق"]),
    ("الجامعة", ["محاضرة", "اختبار", "دكتور", "درجات", "غياب"]),
    ("المطار", ["طائرة", "سفر", "جواز", "بوابة", "رحلة"]),
]

GENERAL_FEUD = [
    ("اذكر شيئًا ينساه الشخص قبل السفر", ["الشاحن", "الجواز", "الملابس", "الفلوس", "العطر", "السماعات"]),
    ("اذكر شيئًا يخاف منه كثير من الناس", ["الثعابين", "الظلام", "الموت", "الحشرات", "المرتفعات", "الوحدة"]),
    ("اذكر شيئًا يطلبه الناس من المطعم", ["برجر", "بيتزا", "دجاج", "بطاطس", "شاورما", "مشروب"]),
    ("اذكر سببًا للتأخر عن موعد", ["النوم", "الزحمة", "نسيان الوقت", "السيارة", "التجهيز", "المواصلات"]),
    ("اذكر شيئًا يضيع باستمرار", ["المفاتيح", "الجوال", "المحفظة", "السماعات", "الشاحن", "النظارة"]),
]

ANIME_FEUD = [
    ("اذكر شخصية أنمي معروفة بقوتها", ["غوكو", "سايتاما", "كايدو", "مادارا", "إيتشيغو", "لوفي"]),
    ("اذكر معركة أنمي مشهورة", ["غوكو وفريزا", "ناروتو وساسكي", "لوفي وكايدو", "غون وبيتّو", "إيرين وراينر", "إيتشيغو وآيزن"]),
    ("اذكر شخصية أنمي ذكية", ["لايت", "إل", "ليلوش", "سينكو", "أيزن", "شikamaru"]),
    ("اذكر أنمي فيه قراصنة أو مغامرات", ["ون بيس", "هنتر", "ناروتو", "فيري تيل", "بلاك كلوفر", "ماغي"]),
]

ANIME_QUESTIONS = [
    ("ما اسم طاقم لوفي؟", ["قبعة القش", "قراصنة قبعة القش"]),
    ("من والد لوفي؟", ["مونكي دي دراغون", "دراغون"]),
    ("ما اسم سيف زورو المعروف؟", ["وادو إيتشيمونجي", "وادو"]),
    ("من قائد قراصنة الوحوش؟", ["كايدو"]),
    ("ما لقب مارشال دي تيتش؟", ["اللحية السوداء", "بلاكبيرد"]),
    ("من مؤلف ون بيس؟", ["إييتشيرو أودا", "أودا"]),
]

CASES = [
    ("الغرفة المغلقة", "وجدوا رجلًا داخل غرفة مغلقة من الداخل، والنافذة مفتوحة. الحقيقة: كان في الغرفة ثلج ذاب، وكان الرجل دمية ثلج."),
    ("الشاهد الكاذب", "قال الشاهد إنه رأى السارق وقت الظهر، لكن ظل المبنى كان في الجهة الخطأ. الحقيقة: وصف وقتًا لم يكن فيه بالمكان."),
    ("رسالة منتصف الليل", "وصلت رسالة بعد وفاة صاحبها. الحقيقة: كانت رسالة مجدولة مسبقًا."),
    ("اختفاء اللوحة", "اختفت لوحة من معرض مراقب. الحقيقة: اللوحة الأصلية استبدلت بنسخة خلال الصيانة."),
    ("المصعد الغريب", "رجل يصعد للطابق العاشر وينزل من السابع. الحقيقة: قصير القامة ولا يصل لزر العاشر إلا بمساعدة."),
]

# كلمات الحل لكل قضية: يفوز من يذكر كلمة من مجموعتين مختلفتين. التلميح = أول كلمة في المجموعة.
CASE_KEYS = {
    "الغرفة المغلقة": [["ثلج", "الثلج"], ["ذاب", "ذوبان", "يذوب", "دمية"]],
    "الشاهد الكاذب": [["وقت", "الوقت", "وقتا", "توقيت"], ["ظل", "الظل", "الظلال"]],
    "رسالة منتصف الليل": [["مجدولة", "مجدول", "جدولة"], ["مسبقا", "مسبق", "تلقائية", "تلقائي"]],
    "اختفاء اللوحة": [["نسخة", "مزورة", "تقليد", "مقلدة"], ["استبدال", "استبدلت", "بدلوا", "الصيانة", "صيانة"]],
    "المصعد الغريب": [["قصير", "قصيرة", "القامة", "قامة"], ["زر", "الزر", "يصل", "يوصل"]],
}

HOTEL_EVENTS = [
    "تسمعون طرقًا من الغرفة 13 رغم أن سجل الفندق يقول إنها فارغة.",
    "تظهر بطاقة مفتاح جديدة تحت باب أحد اللاعبين.",
    "الكاميرات تعرض الممر فارغًا، لكن عدد الظلال في التسجيل ثلاثة.",
    "وصلت رسالة مجهولة: لا تثقوا بالشخص الذي يحمل المفتاح الأزرق.",
]


# ----------------------------- أدوات عامة -----------------------------

def member_list(interaction: discord.Interaction) -> list[discord.Member]:
    if interaction.guild is None:
        return []
    return [m for m in interaction.guild.members if not m.bot]


async def send_private(member: discord.Member, text: str):
    try:
        await member.send(text)
        return True
    except discord.Forbidden:
        return False


_AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def norm(t: str) -> str:
    t = t.translate(_AR).strip().lower()
    t = re.sub("[\u064B-\u0652\u0640]", "", t)
    t = re.sub("[أإآ]", "ا", t)
    return t.replace("ة", "ه").replace("ى", "ي")


async def messages(bot, channel, seconds: float):
    """يمرّ على رسائل اللاعبين في القناة حتى ينتهي الوقت."""
    loop = asyncio.get_running_loop()
    end = loop.time() + seconds
    while True:
        left = end - loop.time()
        if left <= 0:
            return
        try:
            m = await bot.wait_for(
                "message", timeout=left,
                check=lambda m: m.channel.id == channel.id and not m.author.bot)
        except asyncio.TimeoutError:
            return
        yield m


CLUES = [
    "وُجدت بصمات على النافذة الخلفية.",
    "شهد أحد الجيران أن الأضواء انطفأت قبل منتصف الليل.",
    "هناك أثر طين على السجادة قرب الباب.",
    "الكاميرا الأمامية توقفت عن العمل لعشر دقائق.",
    "سُمع صوت إغلاق باب في الساعة الثانية فجرًا.",
    "وُجدت قفازات مرمية خلف المبنى.",
    "الهاتف المفقود آخر اتصال له كان قبل الجريمة بساعة.",
    "رائحة عطر قوي في الغرفة لا تخص الضحية.",
    "مفتاح الغرفة لم يكن مكسورًا، فالقاتل دخل بهدوء.",
    "أحدهم غيّر روايته مرتين أثناء التحقيق.",
]


@dataclass
class CrimeGame:
    channel_id: int
    players: list[int]
    roles: dict[int, str]
    round_no: int = 1
    votes: dict[int, int] = field(default_factory=dict)
    silenced: set[int] = field(default_factory=set)
    used: set[str] = field(default_factory=set)
    clues: list[str] = field(default_factory=list)
    active: bool = True


@dataclass
class KingGame:
    channel_id: int
    players: list[int]
    roles: dict[int, str]
    king_id: int
    round_no: int = 1
    votes: dict[int, int] = field(default_factory=dict)
    used: set[str] = field(default_factory=set)
    active: bool = True
    public_speaker: Optional[int] = None


class Verdict(discord.ui.View):
    def __init__(self, accused_id: int):
        super().__init__(timeout=None)
        self.accused_id, self.votes = accused_id, {}

    async def _vote(self, i: discord.Interaction, guilty: bool):
        if i.user.id == self.accused_id:
            return await i.response.send_message("المتهم ما يصوّت.", ephemeral=True)
        self.votes[i.user.id] = guilty
        await i.response.send_message("تم تسجيل صوتك.", ephemeral=True)

    @discord.ui.button(label="مذنب", emoji="🔨", style=discord.ButtonStyle.danger)
    async def guilty(self, i: discord.Interaction, b: discord.ui.Button):
        await self._vote(i, True)

    @discord.ui.button(label="بريء", emoji="🕊️", style=discord.ButtonStyle.success)
    async def innocent(self, i: discord.Interaction, b: discord.ui.Button):
        await self._vote(i, False)


# ----------------------------- واجهة اللعبة -----------------------------

class MarcusGames(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.crime_games: dict[int, CrimeGame] = {}
        self.king_games: dict[int, KingGame] = {}
        self.busy: set[int] = set()  # قنوات فيها لعبة يديرها البوت الآن

    async def claim(self, interaction: discord.Interaction) -> bool:
        if interaction.channel_id in self.busy:
            await interaction.response.send_message("فيه لعبة شغّالة في هذه القناة الآن.", ephemeral=True)
            return False
        self.busy.add(interaction.channel_id)
        return True

    # 1) التلميحات والكلمات الممنوعة (البوت هو الهوست)
    @app_commands.command(name="word_hint", description="ابدأ تحدي التلميحات والكلمات الممنوعة")
    async def word_hint(self, interaction: discord.Interaction):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            answer, forbidden = random.choice(WORD_BANK)
            who = interaction.user
            if not await send_private(who, f"🎭 كلمتك: **{answer}**\n🚫 ممنوع: {', '.join(forbidden)}"):
                return await interaction.response.send_message(
                    "فعّل استقبال الرسائل الخاصة حتى أرسل لك الكلمة.", ephemeral=True)
            await interaction.response.send_message(
                f"🎭 **تحدي التلميحات**\n{who.mention} وصلته الكلمة بالخاص ويشرحها بدون هذه الكلمات:\n"
                f"🚫 {', '.join(forbidden)}\n⏱️ 60 ثانية. أول من يكتب الكلمة الصحيحة يفوز، "
                "ومن ينطق كلمة ممنوعة أو الكلمة نفسها يخسر.")
            result = f"⏰ انتهى الوقت ولا أحد عرف الكلمة. الكلمة: **{answer}**"
            async for m in messages(self.bot, ch, 60):
                t = norm(m.content)
                if m.author.id == who.id:
                    if norm(answer) in t or any(norm(f) in t for f in forbidden):
                        result = f"🚫 {who.mention} نطق كلمة ممنوعة وخسر! الكلمة: **{answer}**"
                        break
                elif norm(answer) in t:
                    result = f"🏆 {m.author.mention} عرف الكلمة: **{answer}**"
                    break
            await ch.send(result)
        finally:
            self.busy.discard(cid)

    # 2) قصة رقم عشوائي
    @app_commands.command(name="random_story", description="اختر رقمًا عشوائيًا واكتب قصة مضحكة")
    async def random_story(self, interaction: discord.Interaction):
        titles = [
            "يوم اختفى الملك من القصر", "اجتماع القراصنة الفاشل",
            "الشخص الذي باع ظله", "رحلة إلى كوكب المطاعم",
            "محاكمة أغبى مجرم", "الضيف الذي لم يكن مدعوًا",
            "آخر يوم في الجامعة", "سر الصندوق الأزرق",
            "ملك نسي أنه ملك", "مغامرة في بقالة آخر الليل",
            "الرحلة التي بدأت بكذبة", "اجتماع الأشرار",
            "المواطن الذي أصبح أسطورة", "لغز المصعد",
            "يوم قرر الجميع الصمت", "المسابقة المستحيلة",
            "الكنز الموجود تحت السرير", "اختفاء الإنترنت",
            "الشرطي الذي ضاع", "الاجتماع مع نسخة المستقبل",
            "قضية الحذاء المفقود", "الطباخ الذي لا يعرف الطبخ",
            "الملك ضد شعبه", "مهمة إنقاذ آخر قطعة بيتزا",
            "الضيف القادم من زمن آخر", "المتهم الذي نسي التهمة",
            "المدينة التي مُنع فيها الضحك", "المؤتمر السري",
            "المغامرة داخل الثلاجة", "الزعيم الذي يخاف من الدجاج",
        ]
        n = random.randint(1, 30)
        await interaction.response.send_message(
            f"🎲 الرقم: **{n}**\n📖 عنوان القصة: **{titles[n-1]}**\n"
            "⏱️ أمام اللاعب دقيقة واحدة لتأليف قصة، ثم يصوّت الحضور لأفضل قصة."
        )

    # 3) لستة اللاعبين / Family Feud (البوت يدير الأسئلة والنقاط)
    @app_commands.command(name="family_feud", description="سؤال لستة اللاعبين بإجابات مخفية")
    @app_commands.describe(mode="اختر نوع الأسئلة", rounds="عدد الأسئلة")
    @app_commands.choices(mode=[
        app_commands.Choice(name="عام", value="general"),
        app_commands.Choice(name="أنمي", value="anime"),
    ])
    async def family_feud(self, interaction: discord.Interaction, mode: app_commands.Choice[str],
                          rounds: app_commands.Range[int, 1, 5] = 3):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            pool = ANIME_FEUD if mode.value == "anime" else GENERAL_FEUD
            picked = random.sample(pool, min(rounds, len(pool)))
            await interaction.response.send_message(
                f"📝 **FAMILY FEUD – {'ANIME' if mode.value == 'anime' else 'GENERAL'}**\n"
                f"{len(picked)} أسئلة، 40 ثانية لكل سؤال. كل لاعب له تخمين واحد في كل سؤال.")
            scores: dict[int, int] = {}
            for n, (question, answers) in enumerate(picked, 1):
                found: dict[int, int] = {}  # فهرس الإجابة -> صاحبها

                def board():
                    rows = [f"{i+1}. " + (f"**{a}** — {30-i*4} ({ch.guild.get_member(found[i]).display_name})"
                                           if i in found else "▫️▫️▫️")
                            for i, a in enumerate(answers)]
                    return f"❓ **السؤال {n}/{len(picked)}:** {question}\n" + "\n".join(rows)

                msg = await ch.send(board())
                guessed: set[int] = set()
                async for m in messages(self.bot, ch, 40):
                    if m.author.id in guessed:
                        continue
                    guessed.add(m.author.id)
                    t = norm(m.content)
                    for i, a in enumerate(answers):
                        if i not in found and norm(a) == t:
                            found[i] = m.author.id
                            scores[m.author.id] = scores.get(m.author.id, 0) + 30 - i * 4
                            await m.add_reaction("✅")
                            await msg.edit(content=board())
                            break
                    if len(found) == len(answers):
                        break
                missed = [f"{i+1}. {a}" for i, a in enumerate(answers) if i not in found]
                await ch.send("⏱️ انتهى السؤال." + (f" الإجابات الباقية: {' | '.join(missed)}" if missed else ""))
            if scores:
                top = sorted(scores.items(), key=lambda x: -x[1])
                await ch.send("🏁 **النتيجة النهائية**\n" + "\n".join(
                    f"{'🏆' if k == 0 else '▫️'} <@{u}> — **{p}** نقطة" for k, (u, p) in enumerate(top)))
            else:
                await ch.send("🏁 انتهت اللعبة ولا أحد سجّل نقاطًا.")
        finally:
            self.busy.discard(cid)

    # 4) تحدي أسئلة الأنمي
    @app_commands.command(name="anime_quiz", description="اسحب سؤال أنمي عشوائي")
    async def anime_quiz(self, interaction: discord.Interaction):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            q, answers = random.choice(ANIME_QUESTIONS)
            await interaction.response.send_message(f"🍥 **سؤال أنمي** (20 ثانية)\n{q}")
            ok = [norm(a) for a in answers]
            result = f"⏰ انتهى الوقت. الإجابة: **{answers[0]}**"
            async for m in messages(self.bot, ch, 20):
                if norm(m.content) in ok:
                    await m.add_reaction("✅")
                    result = f"🏆 {m.author.mention} أجاب صح: **{answers[0]}**"
                    break
            await ch.send(result)
        finally:
            self.busy.discard(cid)

    # 5) المحقق والمجرم (قضية)
    @app_commands.command(name="detective_case", description="ابدأ قضية تحقيق، والبوت يحكم على النظريات")
    async def detective_case(self, interaction: discord.Interaction):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            title, text = random.choice(CASES)
            story, truth = [x.strip() for x in text.split("الحقيقة:")]
            groups = CASE_KEYS[title]
            await interaction.response.send_message(
                f"🕵️ **قضية: {title}**\n{story}\n"
                "⏱️ 3 دقائق. اكتبوا نظرياتكم في الشات، وأنا أحكم عليها. أعطيكم تلميحًا بعد دقيقة وتلميحًا آخر بعد دقيقتين.")

            async def hint(delay, word):
                await asyncio.sleep(delay)
                await ch.send(f"💡 تلميح: الحل له علاقة بكلمة **{word}**")

            tasks = [asyncio.create_task(hint(60 * (k + 1), g[0])) for k, g in enumerate(groups)]
            result = f"⏰ انتهى الوقت. الحل: {truth}"
            try:
                async for m in messages(self.bot, ch, 180):
                    words = {norm(w) for w in re.findall(r"\w+", m.content)}
                    hits = sum(1 for g in groups if any(norm(v) in words for v in g))
                    if hits >= 2:
                        await m.add_reaction("🎯")
                        result = f"🎯 {m.author.mention} حلّها! الحل: {truth}"
                        break
            finally:
                for t in tasks:
                    t.cancel()
            await ch.send(result)
        finally:
            self.busy.discard(cid)

    # 6) الفندق رقم 13
    @app_commands.command(name="hotel_13", description="ابدأ حدثًا من لعبة الفندق رقم 13")
    async def hotel_13(self, interaction: discord.Interaction):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            await interaction.response.send_message(
                f"🏨 **الفندق رقم 13**\n📢 الحدث: {random.choice(HOTEL_EVENTS)}\n"
                "⏱️ عندكم 90 ثانية للنقاش، ثم أفتح التصويت.")
            await asyncio.sleep(90)
            await ch.send("🗳️ **التصويت!** منشن الشخص الأكثر اشتباهًا خلال 30 ثانية (صوت واحد لكل لاعب).")
            votes: dict[int, int] = {}
            async for m in messages(self.bot, ch, 30):
                targets = [u for u in m.mentions if not u.bot]
                if targets and m.author.id not in votes:
                    votes[m.author.id] = targets[0].id
                    await m.add_reaction("🗳️")
            if not votes:
                return await ch.send("ما صوّت أحد، الفندق ينجو هذه المرة 🏨")
            counts: dict[int, int] = {}
            for t in votes.values():
                counts[t] = counts.get(t, 0) + 1
            top = max(counts.values())
            names = " و".join(f"<@{u}>" for u, c in counts.items() if c == top)
            await ch.send(f"🚨 الأكثر اشتباهًا: {names} بـ **{top}** صوت.")
        finally:
            self.busy.discard(cid)

    # 7) المجرم بيننا - نسخة 3 لاعبين
    @app_commands.command(name="among_criminal", description="ابدأ المجرم بيننا لثلاثة لاعبين")
    @app_commands.describe(player1="اللاعب الأول", player2="اللاعب الثاني", player3="اللاعب الثالث")
    async def among_criminal(self, interaction: discord.Interaction,
                             player1: discord.Member, player2: discord.Member,
                             player3: discord.Member):
        players = [player1, player2, player3]
        if len({p.id for p in players}) != 3 or any(p.bot for p in players):
            return await interaction.response.send_message("اختر ثلاثة لاعبين مختلفين وغير آليين.", ephemeral=True)
        roles = ["مجرم", "محقق", "شاهد"]
        random.shuffle(roles)
        for p, role in zip(players, roles):
            await send_private(p, f"🎭 دورك في المجرم بيننا: **{role}**")
        await interaction.response.send_message(
            "🔎 بدأت لعبة **المجرم بيننا**. لكل لاعب 3 أسئلة، و10 ثوانٍ للإجابة عن كل سؤال. "
            "بعدها اتهام واحد وتصويت نهائي. المجرم يحاول النجاة، والمحقق والشاهد يكشفانه."
        )

    # 8) محكمة ون بيس المجنونة (البوت هو القاضي)
    @app_commands.command(name="one_piece_court", description="ابدأ محكمة ون بيس المجنونة")
    @app_commands.describe(accused="المتهم", lawyer="المحامي (اختياري)")
    async def one_piece_court(self, interaction: discord.Interaction, accused: discord.Member,
                              lawyer: Optional[discord.Member] = None):
        if not await self.claim(interaction):
            return
        cid, ch = interaction.channel_id, interaction.channel
        try:
            await interaction.response.send_message(
                f"⚖️ **محكمة ون بيس المجنونة** — أنا القاضي.\nالمتهم: {accused.mention}"
                + (f"\nالمحامي: {lawyer.mention}" if lawyer else "")
                + "\nلكل طرف 30 ثانية للمرافعة، ثم يصوّت الحضور.")
            await ch.send(f"🎤 {accused.mention} مرافعتك الآن (30 ثانية)")
            await asyncio.sleep(30)
            if lawyer:
                await ch.send(f"🎤 {lawyer.mention} مرافعتك الآن (30 ثانية)")
                await asyncio.sleep(30)
            view = Verdict(accused.id)
            vm = await ch.send("🔨 **التصويت (20 ثانية):** هل المتهم مذنب؟", view=view)
            await asyncio.sleep(20)
            view.stop()
            await vm.edit(view=None)
            g = sum(view.votes.values())
            i = len(view.votes) - g
            verdict = "مذنب 🔨" if g > i else "بريء 🕊️"
            await ch.send(f"⚖️ الحكم: {accused.mention} **{verdict}** (مذنب {g} / بريء {i})")
        finally:
            self.busy.discard(cid)

    # ------------------ اللعبة الجديدة: المجرم والأدوار ------------------

    @app_commands.command(name="crime_start", description="ابدأ لعبة كشف المجرم وتوزيع الأدوار السرية")
    @app_commands.describe(players="منشن اللاعبين مفصولين بمسافة")
    async def crime_start(self, interaction: discord.Interaction, players: str):
        members = []
        for token in players.split():
            if token.startswith("<@") and token.endswith(">"):
                raw = token.replace("<@", "").replace("!", "").replace(">", "")
                try:
                    m = interaction.guild.get_member(int(raw))
                    if m and not m.bot and m not in members:
                        members.append(m)
                except ValueError:
                    pass
        if len(members) < 6:
            return await interaction.response.send_message("تحتاج اللعبة إلى 6 لاعبين على الأقل.", ephemeral=True)
        if interaction.channel_id in self.crime_games and self.crime_games[interaction.channel_id].active:
            return await interaction.response.send_message("هناك لعبة مجرم قائمة في هذه القناة.", ephemeral=True)

        role_names = ["محقق", "قاضي", "محامي", "شرطي", "رئيس قسم الشرطة", "شاهد", "مجرم"]
        roles = {m.id: "مواطن" for m in members}
        chosen = random.sample(members, min(len(role_names), len(members)))
        for m, role in zip(chosen, role_names):
            roles[m.id] = role
        game = CrimeGame(interaction.channel_id, [m.id for m in members], roles)
        self.crime_games[interaction.channel_id] = game

        for m in members:
            role = roles[m.id]
            ability = {
                "محقق": "قبل التصويت اختر لاعبين اثنين، وسيُعلن هل هما صالحان أم أحدهما/كلاهما مجرم.",
                "قاضي": "عند كشف بطاقتك يصبح صوتك بصوتين.",
                "محامي": "مرة واحدة: ألغِ جولة تصويت واحمِ الشخص الذي كان سيخرج.",
                "شرطي": "مرة واحدة: اكشف بطاقتك وأسكت لاعبًا جولة كاملة؛ وإذا صُوّت عليه يُطرد فورًا.",
                "رئيس قسم الشرطة": "رتّب المتحدثين، ومرة واحدة عطّل قدرة لاعب تختاره.",
                "شاهد": "اطلب دليلًا إضافيًا خاصًا، واحتفظ به أو افصح عنه؛ لديك محاولة واحدة لاتهام المجرم.",
                "مجرم": "لا تصلك معلومة الدليل العامة. اندمج مع اللاعبين وحاول تجنب التصويت.",
                "مواطن": "استنتج هوية المجرم من الأدلة والنقاش والتصويت.",
            }[role]
            await send_private(m, f"🕵️ دورك: **{role}**\nقدرتك: {ability}")
        await interaction.response.send_message(
            f"🕵️ بدأت لعبة كشف المجرم مع **{len(members)}** لاعبين.\n"
            "تم إرسال الأدوار بالخاص. أنا الهوست: أرسل الأدلة للجميع ما عدا المجرم. "
            "استخدموا `/crime_clue` لطلب دليل مني، و`/crime_vote` للتصويت، و`/crime_status` لعرض الحالة. المحقق يستخدم `/crime_investigate`."
        )

    @app_commands.command(name="crime_clue", description="اطلب دليل الجولة من البوت")
    async def crime_clue(self, interaction: discord.Interaction):
        game = self.crime_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        left = [c for c in CLUES if c not in game.clues]
        if not left:
            return await interaction.response.send_message("انتهت الأدلة المتاحة، صوّتوا الآن.", ephemeral=True)
        clue = random.choice(left)
        game.clues.append(clue)
        criminal_ids = {uid for uid, role in game.roles.items() if role == "مجرم"}
        for uid in game.players:
            if uid not in criminal_ids:
                member = interaction.guild.get_member(uid)
                if member:
                    await send_private(member, f"📌 دليل الجولة {game.round_no}: {clue}")
        await interaction.response.send_message(
            f"📌 أرسلت دليل الجولة {game.round_no} للجميع ما عدا المجرم.")
        game.round_no += 1
        game.votes.clear()

    @app_commands.command(name="crime_investigate", description="للمحقق: افحص لاعبين اثنين")
    async def crime_investigate(self, interaction: discord.Interaction,
                                first: discord.Member, second: discord.Member):
        game = self.crime_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        if game.roles.get(interaction.user.id) != "محقق":
            return await interaction.response.send_message("هذا الأمر للمحقق فقط.", ephemeral=True)
        if first.id == second.id or first.id not in game.players or second.id not in game.players:
            return await interaction.response.send_message("اختر لاعبين مختلفين من اللاعبين.", ephemeral=True)
        key = f"inv:{game.round_no}"
        if key in game.used:
            return await interaction.response.send_message("فحصت هذه الجولة بالفعل.", ephemeral=True)
        game.used.add(key)
        bad = any(game.roles.get(u.id) == "مجرم" for u in (first, second))
        await interaction.response.send_message(
            "⚠️ أحدهما أو كلاهما مجرم." if bad else "✅ كلاهما صالحان.", ephemeral=True)

    @app_commands.command(name="crime_vote", description="صوّت على اللاعب المشتبه به")
    async def crime_vote(self, interaction: discord.Interaction, suspect: discord.Member):
        game = self.crime_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        if interaction.user.id not in game.players or suspect.id not in game.players:
            return await interaction.response.send_message("التصويت متاح للاعبين فقط.", ephemeral=True)
        game.votes[interaction.user.id] = suspect.id
        await interaction.response.send_message(f"🗳️ تم تسجيل تصويتك على {suspect.mention}.", ephemeral=True)
        if len(game.votes) == len(game.players):
            counts = {}
            for target in game.votes.values():
                counts[target] = counts.get(target, 0) + (2 if game.roles.get(target) == "قاضي" else 1)
            top = max(counts, key=counts.get)
            role = game.roles.get(top, "مواطن")
            if role == "مجرم":
                result = f"✅ تم كشف المجرم! {interaction.guild.get_member(top).mention} كان المجرم."
            else:
                result = f"❌ تم إخراج {interaction.guild.get_member(top).mention} وكان دوره **{role}**."
            await interaction.channel.send(result)
            game.active = False

    @app_commands.command(name="crime_status", description="اعرض حالة لعبة المجرم")
    async def crime_status(self, interaction: discord.Interaction):
        game = self.crime_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة نشطة.", ephemeral=True)
        await interaction.response.send_message(
            f"🕵️ الجولة الحالية: **{game.round_no}**\n"
            f"عدد اللاعبين: **{len(game.players)}**\n"
            f"الأصوات المسجلة: **{len(game.votes)}**\n"
            "الأدوار سرية ولا تُعرض هنا."
        )

    # ----------------------------- لعبة الملك -----------------------------

    @app_commands.command(name="king_start", description="ابدأ لعبة الملك ووزّع الأدوار")
    @app_commands.describe(king="الشخص الذي يبدأ ملكًا", players="منشن بقية اللاعبين مفصولين بمسافة")
    async def king_start(self, interaction: discord.Interaction, king: discord.Member, players: str):
        if king.bot:
            return await interaction.response.send_message("لا يمكن اختيار بوت كملك.", ephemeral=True)
        members = [king]
        for token in players.split():
            if token.startswith("<@") and token.endswith(">"):
                raw = token.replace("<@", "").replace("!", "").replace(">", "")
                try:
                    m = interaction.guild.get_member(int(raw))
                    if m and not m.bot and m not in members:
                        members.append(m)
                except ValueError:
                    pass
        if len(members) < 8:
            return await interaction.response.send_message("لعبة الملك تحتاج 8 لاعبين على الأقل.", ephemeral=True)
        if interaction.channel_id in self.king_games and self.king_games[interaction.channel_id].active:
            return await interaction.response.send_message("هناك لعبة ملك نشطة في هذه القناة.", ephemeral=True)

        roles = {m.id: "مواطن" for m in members}
        roles[king.id] = "ملك"
        available = [m for m in members if m.id != king.id]
        # الأمير يختاره الملك قبل توزيع البطاقات؛ يختاره النظام عشوائيًا من الباقين.
        random.shuffle(available)
        role_sequence = ["أمير", "حارس", "وزير", "وزير كاذب", "مغتال", "مغتال",
                         "مساعد مغتال", "قائد الثورة", "الرحال"]
        for m, role in zip(available, role_sequence):
            roles[m.id] = role
        game = KingGame(interaction.channel_id, [m.id for m in members], roles, king.id)
        self.king_games[interaction.channel_id] = game

        for m in members:
            role = roles[m.id]
            details = {
                "ملك": "أنت الملك. تتحكم بترتيب الحديث، وتسكت لاعبين، وتخرج لاعبًا من الجولة، وتمنح الألقاب. اختر قراراتك بحذر.",
                "أمير": "تعرف هوية الملك. احمه واكتشف المغتالين. لديك محاولة قتل واحدة؛ إذا أصبت مغتالًا يُكشف ويخرج، وإذا أخطأت يخرج مواطن.",
                "حارس": "يحمي الملك أو الأمير مرة واحدة، ويموت بدلًا عن أحدهما إذا استُهدف.",
                "وزير": "يحمي هوية الملك ويدّعي أنه الملك. يختاره الملك في الجولة الثالثة.",
                "وزير كاذب": "أنت مغتال اختير وزيرًا بالخطأ. حاول استغلال قربك من الملك.",
                "مغتال": "هدفك قتل الملك. بالتعاون مع المغتالين تستطيعون اختيار لاعب لكشف بطاقته كل ثلاث جولات.",
                "مساعد مغتال": "تعرف المغتالين وهم لا يعرفونك. تساعدهم في اختيار ضحية كل جولتين.",
                "قائد الثورة": "قد تقود المواطنين ضد الملك. إذا ظهرت قيادة الثورة تتغير موازين اللعبة وتبدأ مرحلة العصيان.",
                "الرحال": "هويتك لا تُكشف. لك إقصاء لاعب مرة واحدة، وسؤال عن بطاقة لاعب كل جولة. صوتك النهائي بصوتين.",
                "مواطن": "راقب قرارات الملك وحاول استنتاج الأطراف."
            }.get(role, "راقب مجريات اللعبة.")
            await send_private(m, f"👑 بطاقتك: **{role}**\n{details}")
        await interaction.response.send_message(
            f"👑 بدأت لعبة الملك! الملك هو {king.mention}.\n"
            f"عدد اللاعبين: **{len(members)}**. تم إرسال البطاقات بالخاص.\n"
            "الأوامر: `/king_order` لترتيب الكلام وقرارات الملك، `/king_vote` للتصويت، "
            "`/king_status` للحالة، `/king_pick` لاختيار الأمير والحارس والوزير، و`/king_reveal` للرحال."
        )

    @app_commands.command(name="king_order", description="أعلن قرارات الملك وترتيب الحديث")
    @app_commands.describe(silence1="اللاعب الأول الذي سيتم إسكاتُه", silence2="اللاعب الثاني الذي سيتم إسكاتُه",
                           remove="لاعب يخرج من الجولة", first="من يبدأ الحديث", last="من ينهي الحديث")
    async def king_order(self, interaction: discord.Interaction, silence1: discord.Member,
                         silence2: discord.Member, remove: discord.Member,
                         first: discord.Member, last: discord.Member):
        game = self.king_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if interaction.user.id != game.king_id:
            return await interaction.response.send_message("هذا الأمر مخصص للملك الحالي.", ephemeral=True)
        game.used.add(f"silence:{silence1.id}:{game.round_no}")
        game.used.add(f"silence:{silence2.id}:{game.round_no}")
        game.used.add(f"removed:{remove.id}:{game.round_no}")
        await interaction.response.send_message(
            f"📜 **أوامر الملك – الجولة {game.round_no}**\n"
            f"🔇 الصامتان: {silence1.mention} و{silence2.mention}\n"
            f"🚪 خارج الجولة: {remove.mention}\n"
            f"🎙️ يبدأ الحديث: {first.mention}\n"
            f"🏁 ينتهي الحديث: {last.mention}\n"
            "يبدأ النقاش الآن وفق ترتيب الملك."
        )

    @app_commands.command(name="king_vote", description="صوّت في لعبة الملك")
    async def king_vote(self, interaction: discord.Interaction, candidate: discord.Member):
        game = self.king_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if interaction.user.id not in game.players or candidate.id not in game.players:
            return await interaction.response.send_message("هذا التصويت للاعبين فقط.", ephemeral=True)
        game.votes[interaction.user.id] = candidate.id
        await interaction.response.send_message("تم تسجيل صوتك.", ephemeral=True)
        if len(game.votes) >= len(game.players):
            totals = {}
            for voter, target in game.votes.items():
                totals[target] = totals.get(target, 0) + (2 if game.roles.get(voter) == "الرحال" else 1)
            winner = max(totals, key=totals.get)
            old_king = game.king_id
            game.king_id = winner
            game.roles[old_king] = "مواطن"
            game.roles[winner] = "ملك"
            game.round_no += 1
            game.votes.clear()
            await interaction.channel.send(
                f"👑 نتيجة التصويت: {interaction.guild.get_member(winner).mention} أصبح الملك الجديد!\n"
                "على الملك الجديد اختيار الأمير والحارس والوزير عبر `/king_pick`."
            )

    @app_commands.command(name="king_status", description="اعرض حالة لعبة الملك")
    async def king_status(self, interaction: discord.Interaction):
        game = self.king_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        await interaction.response.send_message(
            f"👑 الملك الحالي: <@{game.king_id}>\n"
            f"الجولة: **{game.round_no}** | الأصوات: **{len(game.votes)}**\n"
            "الأدوار سرية."
        )

    @app_commands.command(name="king_reveal", description="للرحال: اسأل البوت عن بطاقة لاعب")
    async def king_reveal(self, interaction: discord.Interaction, player: discord.Member):
        game = self.king_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if game.roles.get(interaction.user.id) != "الرحال":
            return await interaction.response.send_message("هذا الأمر للرحال فقط.", ephemeral=True)
        key = f"reveal:{game.round_no}"
        if key in game.used:
            return await interaction.response.send_message("سألت هذه الجولة بالفعل.", ephemeral=True)
        game.used.add(key)
        role = game.roles.get(player.id, "غير معروف")
        await interaction.response.send_message(f"🃏 بطاقة {player.mention}: **{role}**", ephemeral=True)

    @app_commands.command(name="king_pick", description="للملك: اختر الأمير والحارس والوزير")
    async def king_pick(self, interaction: discord.Interaction, prince: discord.Member,
                        guard: discord.Member, vizier: discord.Member):
        game = self.king_games.get(interaction.channel_id)
        if not game or not game.active:
            return await interaction.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if interaction.user.id != game.king_id:
            return await interaction.response.send_message("هذا الأمر للملك الحالي.", ephemeral=True)
        picks = [(prince, "الأمير"), (guard, "الحارس"), (vizier, "الوزير")]
        if len({m.id for m, _ in picks}) != 3 or any(m.id not in game.players or m.id == game.king_id for m, _ in picks):
            return await interaction.response.send_message("اختر ثلاثة لاعبين مختلفين غير الملك.", ephemeral=True)
        for m, title in picks:
            await send_private(m, f"👑 الملك اختارك **{title}**. بطاقتك السرية ما تغيّرت.")
        await interaction.response.send_message(
            f"👑 الملك عيّن: الأمير {prince.mention}، الحارس {guard.mention}، الوزير {vizier.mention}.")


async def setup(bot: commands.Bot):
    await bot.add_cog(MarcusGames(bot))
