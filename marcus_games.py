"""
MARCUS GAMES - Discord.py 2.x
تُشغَّل من أمر /game في bot.py (القائمة الموحدة). تحميل الملف:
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

# (الكلمة، [5 كلمات ممنوعة]) — الكلمات الممنوعة يشوفها السباي ماستر فقط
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
    ("ميسي", ["كرة", "أرجنتين", "برشلونة", "هدف", "لاعب"]),
    ("كريستيانو رونالدو", ["كرة", "البرتغال", "النصر", "هدف", "سيو"]),
    ("كأس العالم", ["كرة", "مونديال", "منتخب", "ذهبي", "قطر"]),
    ("ماين كرافت", ["مكعبات", "ستيف", "بناء", "كريبر", "لعبة"]),
    ("ببجي", ["باتل", "رويال", "لعبة", "طيارة", "اسكواد"]),
    ("فورتنايت", ["باتل", "رويال", "لعبة", "بناء", "رقص"]),
    ("ناروتو", ["نينجا", "ساسكي", "قرية", "كيوبي", "أنمي"]),
    ("دراغون بول", ["غوكو", "كرات", "تنين", "فريزا", "أنمي"]),
    ("هجوم العمالقة", ["إيرين", "جدار", "عملاق", "أنمي", "ليفاي"]),
    ("ديث نوت", ["لايت", "دفتر", "إل", "أنمي", "ريوك"]),
    ("سبونج بوب", ["إسفنجة", "كرتون", "قاع", "بيكيني", "أصفر"]),
    ("باتمان", ["جوثام", "جوكر", "خفاش", "بطل", "قناع"]),
    ("سوبرمان", ["كريبتون", "خارق", "أزرق", "طائر", "كلارك"]),
    ("بيتزا", ["إيطالي", "جبن", "عجين", "فرن", "شرائح"]),
    ("كبسة", ["أرز", "لحم", "سعودي", "دجاج", "طبق"]),
    ("شاورما", ["دجاج", "لفة", "مطعم", "ثوم", "صاج"]),
    ("قهوة سعودية", ["دلة", "فنجان", "هيل", "عربية", "ضيافة"]),
    ("القهوة", ["كافيين", "فنجان", "مشروب", "بن", "صباح"]),
    ("الشاي", ["كاسة", "مشروب", "سكر", "نعناع", "ساخن"]),
    ("برج خليفة", ["دبي", "أطول", "ناطحة", "الإمارات", "مبنى"]),
    ("مكة", ["الكعبة", "حرم", "حج", "عمرة", "مسلمين"]),
    ("الرياض", ["عاصمة", "السعودية", "مدينة", "نجد", "برج"]),
    ("لندن", ["إنجلترا", "بريطانيا", "عاصمة", "ساعة", "جسر"]),
    ("باريس", ["فرنسا", "برج", "إيفل", "عاصمة", "رومانسي"]),
    ("آيفون", ["أبل", "جوال", "كاميرا", "هاتف", "أندرويد"]),
    ("تيك توك", ["فيديو", "رقص", "تطبيق", "صيني", "مشاهير"]),
    ("يوتيوب", ["فيديو", "قناة", "مشاهدات", "اشتراك", "تطبيق"]),
    ("واتساب", ["رسائل", "تطبيق", "محادثة", "أخضر", "جروب"]),
    ("نتفلكس", ["أفلام", "مسلسلات", "اشتراك", "بث", "مشاهدة"]),
    ("سناب شات", ["صور", "أصفر", "شبح", "تطبيق", "ستوري"]),
    ("الإنترنت", ["شبكة", "واي", "فاي", "موقع", "اتصال"]),
    ("الكهرباء", ["تيار", "مفتاح", "فولت", "نور", "صعق"]),
    ("الطائرة", ["سفر", "مطار", "جناح", "طيار", "تحلق"]),
    ("القطار", ["سكة", "محطة", "عربات", "سفر", "حديد"]),
    ("السيارة", ["سواقة", "عجلات", "بنزين", "محرك", "مقود"]),
    ("الثلاجة", ["تبريد", "مطبخ", "أكل", "باب", "ثلج"]),
    ("المكيف", ["بارد", "صيف", "هواء", "غرفة", "تبريد"]),
    ("الحلاق", ["شعر", "مقص", "صالون", "ماكينة", "قص"]),
    ("الطبيب", ["مستشفى", "مريض", "دواء", "علاج", "عيادة"]),
    ("المعلم", ["مدرسة", "طلاب", "فصل", "شرح", "سبورة"]),
    ("الشرطي", ["قانون", "شرطة", "مجرم", "سيارة", "دورية"]),
    ("رمضان", ["صيام", "شهر", "إفطار", "سحور", "مسلسلات"]),
    ("العيد", ["فرحة", "عيدية", "ملابس", "صلاة", "أضحى"]),
    ("الزواج", ["عروس", "عريس", "حفلة", "فرح", "خاتم"]),
    ("الببغاء", ["طائر", "يقلد", "ريش", "كلام", "ملون"]),
    ("الأسد", ["غابة", "ملك", "زئير", "مفترس", "قط"]),
    ("الجمل", ["صحراء", "سنام", "بدو", "سفينة", "عطش"]),
    ("الصقر", ["طائر", "صيد", "جارح", "عربي", "جناح"]),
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
    ("اذكر شخصية أنمي ذكية", ["لايت", "إل", "ليلوش", "سينكو", "أيزن", "شيكامارو"]),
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

TITLES = [
    "يوم اختفى الملك من القصر", "اجتماع القراصنة الفاشل", "الشخص الذي باع ظله", "رحلة إلى كوكب المطاعم",
    "محاكمة أغبى مجرم", "الضيف الذي لم يكن مدعوًا", "آخر يوم في الجامعة", "سر الصندوق الأزرق",
    "ملك نسي أنه ملك", "مغامرة في بقالة آخر الليل", "الرحلة التي بدأت بكذبة", "اجتماع الأشرار",
    "المواطن الذي أصبح أسطورة", "لغز المصعد", "يوم قرر الجميع الصمت", "المسابقة المستحيلة",
    "الكنز الموجود تحت السرير", "اختفاء الإنترنت", "الشرطي الذي ضاع", "الاجتماع مع نسخة المستقبل",
    "قضية الحذاء المفقود", "الطباخ الذي لا يعرف الطبخ", "الملك ضد شعبه", "مهمة إنقاذ آخر قطعة بيتزا",
    "الضيف القادم من زمن آخر", "المتهم الذي نسي التهمة", "المدينة التي مُنع فيها الضحك", "المؤتمر السري",
    "المغامرة داخل الثلاجة", "الزعيم الذي يخاف من الدجاج",
]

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

# المجرم أولاً حتى يُوزَّع دائماً حتى مع 6 لاعبين
CRIME_ROLES = ["مجرم", "محقق", "شاهد", "قاضي", "محامي", "شرطي", "رئيس قسم الشرطة"]
CRIME_ABILITY = {
    "محقق": "قبل التصويت اختر لاعبين اثنين بـ `/crime investigate`، وسيُعلن هل هما صالحان أم أحدهما/كلاهما مجرم.",
    "قاضي": "عند كشف بطاقتك يصبح صوتك بصوتين.",
    "محامي": "مرة واحدة: ألغِ جولة تصويت واحمِ الشخص الذي كان سيخرج.",
    "شرطي": "مرة واحدة: اكشف بطاقتك وأسكت لاعبًا جولة كاملة؛ وإذا صُوّت عليه يُطرد فورًا.",
    "رئيس قسم الشرطة": "رتّب المتحدثين، ومرة واحدة عطّل قدرة لاعب تختاره.",
    "شاهد": "اطلب دليلًا إضافيًا خاصًا، واحتفظ به أو افصح عنه؛ لديك محاولة واحدة لاتهام المجرم.",
    "مجرم": "لا تصلك الأدلة العامة. اندمج مع اللاعبين وحاول تجنب التصويت.",
    "مواطن": "استنتج هوية المجرم من الأدلة والنقاش والتصويت.",
}

KING_ROLES = ["أمير", "حارس", "وزير", "وزير كاذب", "مغتال", "مغتال", "مساعد مغتال", "قائد الثورة", "الرحال"]
KING_DETAILS = {
    "ملك": "أنت الملك. تتحكم بترتيب الحديث، وتسكت لاعبين، وتخرج لاعبًا من الجولة، وتمنح الألقاب. اختر قراراتك بحذر.",
    "أمير": "تعرف هوية الملك. احمه واكتشف المغتالين. لديك محاولة قتل واحدة؛ إذا أصبت مغتالًا يُكشف ويخرج، وإذا أخطأت يخرج مواطن.",
    "حارس": "يحمي الملك أو الأمير مرة واحدة، ويموت بدلًا عن أحدهما إذا استُهدف.",
    "وزير": "يحمي هوية الملك ويدّعي أنه الملك. يختاره الملك في الجولة الثالثة.",
    "وزير كاذب": "أنت مغتال اختير وزيرًا بالخطأ. حاول استغلال قربك من الملك.",
    "مغتال": "هدفك قتل الملك. بالتعاون مع المغتالين تستطيعون اختيار لاعب لكشف بطاقته كل ثلاث جولات.",
    "مساعد مغتال": "تعرف المغتالين وهم لا يعرفونك. تساعدهم في اختيار ضحية كل جولتين.",
    "قائد الثورة": "قد تقود المواطنين ضد الملك. إذا ظهرت قيادة الثورة تتغير موازين اللعبة وتبدأ مرحلة العصيان.",
    "الرحال": "هويتك لا تُكشف. لك إقصاء لاعب مرة واحدة، وسؤال عن بطاقة لاعب كل جولة. صوتك النهائي بصوتين.",
    "مواطن": "راقب قرارات الملك وحاول استنتاج الأطراف.",
}


# ----------------------------- أدوات عامة -----------------------------

_AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def norm(t: str) -> str:
    t = t.translate(_AR).strip().lower()
    t = re.sub("[\u064B-\u0652\u0640]", "", t)
    t = re.sub("[أإآ]", "ا", t)
    return t.replace("ة", "ه").replace("ى", "ي")


def is_mod(i: discord.Interaction, gs) -> bool:
    p = i.user.guild_permissions
    return p.administrator or p.mute_members or p.manage_channels or i.user.id == gs.host.id


async def hide(m: discord.Message):
    """يخفي رسالة الإجابة عن الباقين (حذف، أو 📝 لو ما فيه صلاحية)."""
    try:
        await m.delete()
    except discord.HTTPException:
        try:
            await m.add_reaction("📝")
        except discord.HTTPException:
            pass


async def nap(gs, seconds: float):
    """انتظار يتوقف فوراً لو انتهت اللعبة (/stop)."""
    try:
        await asyncio.wait_for(gs.done.wait(), seconds)
    except asyncio.TimeoutError:
        pass


async def messages(bot, gs, seconds: float, until=()):
    """رسائل اللاعبين في القناة حتى ينتهي الوقت أو تنتهي اللعبة."""
    loop = asyncio.get_running_loop()
    end = loop.time() + seconds
    while not gs.done.is_set() and not any(e.is_set() for e in until):
        left = end - loop.time()
        if left <= 0:
            return
        try:
            m = await bot.wait_for(
                "message", timeout=min(left, 2),
                check=lambda m: m.channel.id == gs.channel.id and not m.author.bot)
        except asyncio.TimeoutError:
            continue
        yield m


def score_board(scores: dict) -> str:
    top = sorted(scores.items(), key=lambda x: -x[1])
    return "\n".join(f"{'🏆' if k == 0 else '▫️'} <@{u}> — **{p}** نقطة"
                     for k, (u, p) in enumerate(top)) or "ولا أحد سجّل نقاطًا 😅"


class GS:
    """جلسة خفيفة تتوافق مع bot.sessions (الكتم/القفل/الإيقاف)."""

    def __init__(self, channel, host, voice):
        self.channel, self.host, self.voice = channel, host, voice
        self.game, self.players, self.cur, self.stop, self.rounds = "marcus", {}, None, False, 1
        self.done = asyncio.Event()

    def add(self, m):
        self.players.setdefault(m.id, {"m": m, "score": 0, "ok": 0})

    def members(self):
        return [p["m"] for p in self.players.values()]


class LV(discord.ui.View):
    def __init__(self, gs, hi):
        super().__init__(timeout=300)
        self.gs, self.hi, self.go, self.cancel = gs, hi, asyncio.Event(), False

    @discord.ui.button(label="انضمام", emoji="✋", style=discord.ButtonStyle.primary)
    async def join(self, i, b):
        P = self.gs.players
        if i.user.id not in P and len(P) >= self.hi:
            return await i.response.send_message(f"اللعبة ممتلئة ({self.hi} لاعبين)", ephemeral=True)
        self.gs.add(i.user)
        await i.response.send_message(f"انضممت ✅ ({len(P)} لاعب)", ephemeral=True)

    @discord.ui.button(label="ابدأ", emoji="▶️", style=discord.ButtonStyle.success)
    async def start(self, i, b):
        if not is_mod(i, self.gs):
            return await i.response.send_message("للمنظم فقط 🚫", ephemeral=True)
        await i.response.defer(); self.go.set()

    @discord.ui.button(label="إلغاء", emoji="✖️", style=discord.ButtonStyle.secondary)
    async def cancel_(self, i, b):
        if not is_mod(i, self.gs):
            return await i.response.send_message("للمنظم فقط 🚫", ephemeral=True)
        self.cancel = True; await i.response.defer(); self.go.set()


class Priv(discord.ui.View):
    """أزرار تعرض معلومات سرية لصاحب الضغطة فقط (ephemeral)."""

    def __init__(self, items):
        super().__init__(timeout=None)
        for label, emoji, fn in items:
            b = discord.ui.Button(label=label, emoji=emoji, style=discord.ButtonStyle.primary)
            b.callback = self.mk(fn)
            self.add_item(b)

    def mk(self, fn):
        async def cb(i):
            await i.response.send_message(fn(i.user.id) or "أنت مو لاعب في هذه اللعبة.", ephemeral=True)
        return cb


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
    async def guilty(self, i, b):
        await self._vote(i, True)

    @discord.ui.button(label="بريء", emoji="🕊️", style=discord.ButtonStyle.success)
    async def innocent(self, i, b):
        await self._vote(i, False)


@dataclass
class CrimeGame:
    channel_id: int
    players: list
    roles: dict
    gs: object = None
    round_no: int = 1
    votes: dict = field(default_factory=dict)
    used: set = field(default_factory=set)
    clues: list = field(default_factory=list)
    active: bool = True
    task: object = None


@dataclass
class KingGame:
    channel_id: int
    players: list
    roles: dict
    king_id: int
    gs: object = None
    round_no: int = 1
    votes: dict = field(default_factory=dict)
    used: set = field(default_factory=set)
    active: bool = True
    task: object = None


# ----------------------------- الألعاب -----------------------------

class MarcusGames(commands.Cog):
    crime = app_commands.Group(name="crime", description="أوامر لعبة كشف المجرم")
    king = app_commands.Group(name="king", description="أوامر لعبة الملك")

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.crime_games: dict[int, CrimeGame] = {}
        self.king_games: dict[int, KingGame] = {}

    # ---- البنية المشتركة ----
    async def claim(self, i) -> Optional[GS]:
        if i.channel_id in self.bot.sessions:
            await i.response.send_message("فيه لعبة شغّالة في هذا الشات ⚠️", ephemeral=True)
            return None
        gs = GS(i.channel, i.user, i.user.voice.channel if i.user.voice else None)
        gs.add(i.user)
        self.bot.sessions[i.channel_id] = gs
        return gs

    def end(self, gs):
        self.bot.sessions.pop(gs.channel.id, None)
        gs.done.set()

    def hold(self, gs, game):
        async def w():
            await gs.done.wait()
            game.active = False
            self.bot.sessions.pop(gs.channel.id, None)
        game.task = asyncio.create_task(w())

    async def lobby(self, i, gs, title, desc, lo, hi) -> bool:
        v = LV(gs, hi)
        e = discord.Embed(title=title, color=0x8E44AD, description=(
            f"{desc}\n\n👥 من **{lo}** إلى **{hi}** لاعبين.\n"
            "اضغط **انضمام** (لاعبو الروم الصوتي ينضمون تلقائياً) والمنظم يضغط **ابدأ**."))
        await i.response.send_message(embed=e, view=v)
        try:
            await asyncio.wait_for(v.go.wait(), 300)
        except asyncio.TimeoutError:
            v.cancel = True
        if not v.cancel and gs.voice:
            for m in gs.voice.members:
                if not m.bot and len(gs.players) < hi:
                    gs.add(m)
        if v.cancel or len(gs.players) < lo:
            await gs.channel.send("تم إلغاء اللعبة ❌" if v.cancel else f"لازم {lo} لاعبين على الأقل ❌")
            self.end(gs)
            return False
        return True

    async def start(self, i: discord.Interaction, key: str):
        fn = {
            "word_hint": self.word_hint, "story": self.story, "anime_quiz": self.anime_quiz,
            "feud_general": lambda x: self.feud(x, "general"), "feud_anime": lambda x: self.feud(x, "anime"),
            "detective": self.detective, "hotel13": self.hotel, "among": self.among,
            "court": self.court, "crime": self.crime_start, "king": self.king_start,
        }[key]
        await fn(i)

    # 1) التلميحات: الملمّح هو السباي ماستر (يشوف الكلمة والممنوعات)
    async def word_hint(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        if not await self.lobby(i, gs, "🎭 تحدي التلميحات",
                                "**الملمّح (السباي ماستر)** يشوف كلمة سرية وكلمات ممنوعة، ويشرح الكلمة بالصوت أو الشات "
                                "بدون ما ينطق الكلمة أو أي كلمة ممنوعة. الباقين يخمّنون في الشات.", 2, 12):
            return
        try:
            ch = gs.channel
            hinter = random.choice(list(gs.players))
            ans, bad = random.choice(WORD_BANK)

            def txt(u):
                if u == hinter:
                    return (f"🎭 أنت **الملمّح (السباي ماستر)**\nالكلمة: **{ans}**\n🚫 الكلمات الممنوعة: {' ، '.join(bad)}\n"
                            "اشرح الكلمة (صوت أو شات) بدون ما تنطقها ولا تنطق أي كلمة ممنوعة، وإلا تخسر!")
                return "🔎 أنت **مخمّن**: خمّن الكلمة في الشات!"

            await ch.send(embed=discord.Embed(title="🎭 بدأ التحدي! (60 ثانية)", color=0x9B59B6, description=(
                f"🎙️ الملمّح: <@{hinter}>\nالباقين خمّنوا الكلمة في الشات.\n\n"
                "اضغط **دوري** لتعرف دورك سراً. الكلمات الممنوعة ما يشوفها غير الملمّح.")),
                view=Priv([("دوري", "🎭", txt)]))
            result, pts = "⏰ انتهى الوقت ولا أحد عرف الكلمة.", {}
            async for m in messages(self.bot, gs, 60):
                t = norm(m.content)
                if m.author.id == hinter:
                    if norm(ans) in t or any(norm(f) in t for f in bad):
                        result = f"🚫 الملمّح <@{hinter}> كتب كلمة ممنوعة وخسر!"
                        break
                elif norm(ans) in t:
                    gs.add(m.author)
                    result, pts = f"🏆 {m.author.mention} عرف الكلمة!", {m.author.id: 3, hinter: 2}
                    break
            for u, p in pts.items():
                gs.players[u]["score"] += p
            await ch.send(embed=discord.Embed(title="🏁 انتهى التحدي", color=0xF1C40F, description=(
                f"{result}\n\nالكلمة: **{ans}**\n🚫 الكلمات الممنوعة: {' ، '.join(bad)}"
                + ("\n\n" + "\n".join(f"<@{u}> +{p}" for u, p in pts.items()) if pts else ""))))
        finally:
            self.end(gs)

    # 2) قصة رقم عشوائي
    async def story(self, i):
        n = random.randint(1, len(TITLES))
        await i.response.send_message(
            f"🎲 الرقم: **{n}**\n📖 عنوان القصة: **{TITLES[n - 1]}**\n"
            "⏱️ أمام اللاعب دقيقة واحدة لتأليف قصة، ثم يصوّت الحضور لأفضل قصة.")

    # 3) لستة اللاعبين (الإجابات تظهر بعد انتهاء الوقت)
    async def feud(self, i, mode):
        gs = await self.claim(i)
        if not gs:
            return
        try:
            ch = gs.channel
            pool = ANIME_FEUD if mode == "anime" else GENERAL_FEUD
            picked = random.sample(pool, min(3, len(pool)))
            await i.response.send_message(
                f"📝 **لستة اللاعبين – {'أنمي' if mode == 'anime' else 'عام'}**\n"
                f"{len(picked)} أسئلة، 40 ثانية لكل سؤال، وكل لاعب له تخمين واحد. "
                "تخمينك يختفي، والإجابات كلها تظهر بعد انتهاء الوقت.")
            scores: dict[int, int] = {}
            for n, (question, answers) in enumerate(picked, 1):
                if gs.done.is_set():
                    break
                await ch.send(f"❓ **السؤال {n}/{len(picked)}:** {question}\n"
                              + "\n".join(f"{k + 1}. ▫️▫️▫️" for k in range(len(answers))) + "\n⏳ 40 ثانية")
                found: dict[int, int] = {}
                guessed: set[int] = set()
                async for m in messages(self.bot, gs, 40):
                    if m.author.id in guessed:
                        continue
                    guessed.add(m.author.id)
                    t = norm(m.content)
                    for k, a in enumerate(answers):
                        if k not in found and norm(a) == t:
                            found[k] = m.author.id
                            scores[m.author.id] = scores.get(m.author.id, 0) + 30 - k * 4
                            break
                    await hide(m)
                rows = [f"{k + 1}. **{a}** — {30 - k * 4} (<@{found[k]}>)" if k in found else f"{k + 1}. {a} ❌"
                        for k, a in enumerate(answers)]
                await ch.send("⏱️ **انتهى الوقت! الإجابات:**\n" + "\n".join(rows))
            await ch.send("🏁 **النتيجة النهائية**\n" + score_board(scores))
        finally:
            self.end(gs)

    # 4) أسئلة الأنمي (الإجابة بعد انتهاء الوقت)
    async def anime_quiz(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        try:
            ch, loop = gs.channel, asyncio.get_running_loop()
            qs = random.sample(ANIME_QUESTIONS, 3)
            await i.response.send_message("🍥 **أسئلة أنمي** — 3 أسئلة، 20 ثانية لكل سؤال. "
                                          "إجابتك تختفي والإجابة الصحيحة تظهر بعد انتهاء الوقت.")
            scores: dict[int, int] = {}
            for n, (q, answers) in enumerate(qs, 1):
                if gs.done.is_set():
                    break
                await ch.send(f"🍥 **السؤال {n}/3** (20 ثانية)\n{q}")
                ok, hits, t0 = {norm(a) for a in answers}, {}, loop.time()
                async for m in messages(self.bot, gs, 20):
                    if norm(m.content) in ok:
                        hits.setdefault(m.author.id, loop.time() - t0)
                        await hide(m)
                rank = sorted(hits.items(), key=lambda x: x[1])
                lines = []
                for k, (u, dt) in enumerate(rank):
                    p = max(3 - k, 1); scores[u] = scores.get(u, 0) + p
                    lines.append(f"{['🥇', '🥈', '🥉'][k] if k < 3 else '▫️'} <@{u}> +{p} ({dt:.1f} ث)")
                await ch.send(f"⏰ **انتهى الوقت!** الإجابة: **{answers[0]}**\n" + ("\n".join(lines) or "ما أحد جاوب صح 😅"))
            await ch.send("🏁 **النتيجة النهائية**\n" + score_board(scores))
        finally:
            self.end(gs)

    # 5) المحقق والقضية (الحل بعد انتهاء الوقت)
    async def detective(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        tasks = []
        try:
            ch = gs.channel
            title, text = random.choice(CASES)
            story, truth = [x.strip() for x in text.split("الحقيقة:")]
            groups = CASE_KEYS[title]
            await i.response.send_message(
                f"🕵️ **قضية: {title}**\n{story}\n"
                "⏱️ 3 دقائق. اكتبوا نظرياتكم في الشات، وأي نظرية صحيحة تُحذف بصمت. "
                "الحل يظهر بعد انتهاء الوقت. تلميح بعد دقيقة وتلميح بعد دقيقتين.")

            async def hint(delay, word):
                await nap(gs, delay)
                if not gs.done.is_set():
                    await ch.send(f"💡 تلميح: الحل له علاقة بكلمة **{word}**")

            tasks = [asyncio.create_task(hint(60 * (k + 1), g[0])) for k, g in enumerate(groups)]
            solved: list[int] = []
            async for m in messages(self.bot, gs, 180):
                if m.author.id in solved:
                    continue
                words = {norm(w) for w in re.findall(r"\w+", m.content)}
                if sum(1 for g in groups if any(norm(v) in words for v in g)) >= 2:
                    solved.append(m.author.id)
                    await hide(m)
            await ch.send(f"⏰ **انتهى الوقت!** الحل: {truth}\n"
                          + ("🎯 حلّوها: " + " ← ".join(f"<@{u}>" for u in solved) if solved else "ما أحد حلّها 😅"))
        finally:
            for t in tasks:
                t.cancel()
            self.end(gs)

    # 6) الفندق رقم 13
    async def hotel(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        try:
            ch = gs.channel
            await i.response.send_message(
                f"🏨 **الفندق رقم 13**\n📢 الحدث: {random.choice(HOTEL_EVENTS)}\n"
                "⏱️ عندكم 90 ثانية للنقاش، ثم أفتح التصويت.")
            await nap(gs, 90)
            if gs.done.is_set():
                return
            await ch.send("🗳️ **التصويت!** منشن الشخص الأكثر اشتباهًا خلال 30 ثانية (صوت واحد لكل لاعب).")
            votes: dict[int, int] = {}
            async for m in messages(self.bot, gs, 30):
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
            self.end(gs)

    # 7) المجرم بيننا (3 لاعبين)
    async def among(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        if not await self.lobby(i, gs, "🔎 المجرم بيننا", "3 لاعبين: مجرم ومحقق وشاهد.", 3, 3):
            return
        roles = ["مجرم", "محقق", "شاهد"]
        random.shuffle(roles)
        assigned = {m.id: r for m, r in zip(gs.members(), roles)}
        await gs.channel.send(embed=discord.Embed(title="🔎 بدأت لعبة المجرم بيننا", color=0xC0392B, description=(
            "اضغط **دوري** لتعرف دورك سراً.\nلكل لاعب 3 أسئلة، و10 ثوانٍ للإجابة عن كل سؤال. "
            "بعدها اتهام واحد وتصويت نهائي. المجرم يحاول النجاة، والمحقق والشاهد يكشفانه.")),
            view=Priv([("دوري", "🎭", lambda u: f"🎭 دورك: **{assigned[u]}**" if u in assigned else None)]))
        self.end(gs)

    # 8) محكمة ون بيس
    async def court(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        if not await self.lobby(i, gs, "⚖️ محكمة ون بيس المجنونة",
                                "أنا القاضي. يُختار متهم ومحامٍ عشوائياً، والباقين هيئة المحلفين.", 2, 12):
            return
        try:
            ch = gs.channel
            ids = list(gs.players); random.shuffle(ids)
            accused = gs.players[ids[0]]["m"]
            lawyer = gs.players[ids[1]]["m"] if len(ids) >= 3 else None
            await ch.send(f"⚖️ **المحكمة بدأت!**\nالمتهم: {accused.mention}"
                          + (f"\nالمحامي: {lawyer.mention}" if lawyer else "")
                          + "\nلكل طرف 30 ثانية للمرافعة، ثم يصوّت الحضور.")
            await ch.send(f"🎤 {accused.mention} مرافعتك الآن (30 ثانية)")
            await nap(gs, 30)
            if lawyer:
                await ch.send(f"🎤 {lawyer.mention} مرافعتك الآن (30 ثانية)")
                await nap(gs, 30)
            if gs.done.is_set():
                return
            view = Verdict(accused.id)
            vm = await ch.send("🔨 **التصويت (20 ثانية):** هل المتهم مذنب؟", view=view)
            await nap(gs, 20)
            view.stop()
            await vm.edit(view=None)
            g = sum(view.votes.values())
            n = len(view.votes) - g
            await ch.send(f"⚖️ الحكم: {accused.mention} **{'مذنب 🔨' if g > n else 'بريء 🕊️'}** (مذنب {g} / بريء {n})")
        finally:
            self.end(gs)

    # 9) كشف المجرم (6-12 لاعب) — الأدوار والأدلة سرية بأزرار
    async def crime_start(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        if not await self.lobby(i, gs, "🚔 كشف المجرم",
                                "أدوار سرية: مجرم، محقق، شاهد، قاضي، محامي، شرطي، رئيس قسم... والبوت الهوست يعطي الأدلة.", 6, 12):
            return
        members = gs.members()
        roles = {m.id: "مواطن" for m in members}
        for m, role in zip(random.sample(members, min(len(CRIME_ROLES), len(members))), CRIME_ROLES):
            roles[m.id] = role
        game = CrimeGame(gs.channel.id, [m.id for m in members], roles, gs=gs)
        self.crime_games[gs.channel.id] = game
        self.hold(gs, game)

        def role_txt(u):
            r = game.roles.get(u)
            return f"🕵️ دورك: **{r}**\nقدرتك: {CRIME_ABILITY[r]}" if r else None

        def clue_txt(u):
            if u not in game.roles:
                return None
            if game.roles[u] == "مجرم":
                return "🔒 المجرم ما توصله الأدلة."
            return "\n".join(f"📌 {k + 1}. {c}" for k, c in enumerate(game.clues)) or "ما فيه أدلة للحين، اطلبوا دليلاً بـ `/crime clue`."

        await gs.channel.send(embed=discord.Embed(title="🚔 بدأت لعبة كشف المجرم", color=0xC0392B, description=(
            f"عدد اللاعبين: **{len(members)}**\n"
            "🎭 اضغط **دوري** لتعرف دورك، و📌 **أدلتي** لتشوف الأدلة (سراً، ما يشوفها غيرك).\n"
            "الأوامر: `/crime clue` دليل جديد، `/crime vote` تصويت، `/crime status` الحالة، "
            "`/crime investigate` للمحقق.")), view=Priv([("دوري", "🎭", role_txt), ("أدلتي", "📌", clue_txt)]))

    def _crime(self, i):
        g = self.crime_games.get(i.channel_id)
        return g if g and g.active else None

    @crime.command(name="clue", description="اطلب دليل الجولة من البوت")
    async def crime_clue(self, i: discord.Interaction):
        game = self._crime(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        if i.user.id not in game.players:
            return await i.response.send_message("أنت مو لاعب.", ephemeral=True)
        left = [c for c in CLUES if c not in game.clues]
        if not left:
            return await i.response.send_message("انتهت الأدلة المتاحة، صوّتوا الآن.", ephemeral=True)
        game.clues.append(random.choice(left))
        await i.response.send_message(f"📌 وصل دليل الجولة {game.round_no}! اضغط **أدلتي** لتشوفه (ما عدا المجرم).")
        game.round_no += 1
        game.votes.clear()

    @crime.command(name="investigate", description="للمحقق: افحص لاعبين اثنين")
    async def crime_investigate(self, i: discord.Interaction, first: discord.Member, second: discord.Member):
        game = self._crime(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        if game.roles.get(i.user.id) != "محقق":
            return await i.response.send_message("هذا الأمر للمحقق فقط.", ephemeral=True)
        if first.id == second.id or first.id not in game.players or second.id not in game.players:
            return await i.response.send_message("اختر لاعبين مختلفين من اللاعبين.", ephemeral=True)
        key = f"inv:{game.round_no}"
        if key in game.used:
            return await i.response.send_message("فحصت هذه الجولة بالفعل.", ephemeral=True)
        game.used.add(key)
        bad = any(game.roles.get(u.id) == "مجرم" for u in (first, second))
        await i.response.send_message("⚠️ أحدهما أو كلاهما مجرم." if bad else "✅ كلاهما صالحان.", ephemeral=True)

    @crime.command(name="vote", description="صوّت على اللاعب المشتبه به")
    async def crime_vote(self, i: discord.Interaction, suspect: discord.Member):
        game = self._crime(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة مجرم نشطة.", ephemeral=True)
        if i.user.id not in game.players or suspect.id not in game.players:
            return await i.response.send_message("التصويت متاح للاعبين فقط.", ephemeral=True)
        game.votes[i.user.id] = suspect.id
        await i.response.send_message(f"🗳️ تم تسجيل تصويتك على {suspect.mention}.", ephemeral=True)
        if len(game.votes) == len(game.players):
            counts: dict[int, int] = {}
            for target in game.votes.values():
                counts[target] = counts.get(target, 0) + (2 if game.roles.get(target) == "قاضي" else 1)
            top = max(counts, key=counts.get)
            role = game.roles.get(top, "مواطن")
            result = (f"✅ تم كشف المجرم! <@{top}> كان المجرم." if role == "مجرم"
                      else f"❌ تم إخراج <@{top}> وكان دوره **{role}**. المجرم نجا!")
            reveal = "\n".join(f"• <@{u}>: {r}" for u, r in game.roles.items())
            game.active = False
            game.gs.done.set()
            await i.channel.send(f"{result}\n\n🎭 **الأدوار:**\n{reveal}")

    @crime.command(name="status", description="اعرض حالة لعبة المجرم")
    async def crime_status(self, i: discord.Interaction):
        game = self._crime(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة نشطة.", ephemeral=True)
        await i.response.send_message(
            f"🕵️ الجولة الحالية: **{game.round_no}**\nعدد اللاعبين: **{len(game.players)}**\n"
            f"الأصوات المسجلة: **{len(game.votes)}**\nالأدوار سرية ولا تُعرض هنا.")

    # 10) لعبة الملك (8-12 لاعب)
    async def king_start(self, i):
        gs = await self.claim(i)
        if not gs:
            return
        if not await self.lobby(i, gs, "👑 لعبة الملك",
                                "ملك وأمير وحارس ووزير ومغتالين وقائد ثورة... يُختار الملك عشوائياً.", 8, 12):
            return
        members = gs.members()
        random.shuffle(members)
        king, rest = members[0], members[1:]
        roles = {m.id: "مواطن" for m in members}
        roles[king.id] = "ملك"
        for m, role in zip(rest, KING_ROLES):
            roles[m.id] = role
        game = KingGame(gs.channel.id, [m.id for m in members], roles, king.id, gs=gs)
        self.king_games[gs.channel.id] = game
        self.hold(gs, game)

        def card(u):
            r = game.roles.get(u)
            return f"👑 بطاقتك: **{r}**\n{KING_DETAILS[r]}" if r else None

        await gs.channel.send(embed=discord.Embed(title="👑 بدأت لعبة الملك!", color=0xF1C40F, description=(
            f"الملك هو {king.mention}. عدد اللاعبين: **{len(members)}**.\n"
            "اضغط **بطاقتي** لتعرف دورك سراً.\n"
            "الأوامر: `/king order` قرارات الملك، `/king vote` تصويت، `/king status` الحالة، "
            "`/king pick` اختيار الأمير والحارس والوزير، `/king reveal` للرحال. للإنهاء: `/stop`.")),
            view=Priv([("بطاقتي", "👑", card)]))

    def _king(self, i):
        g = self.king_games.get(i.channel_id)
        return g if g and g.active else None

    @king.command(name="order", description="أعلن قرارات الملك وترتيب الحديث")
    @app_commands.describe(silence1="اللاعب الأول الذي سيتم إسكاتُه", silence2="اللاعب الثاني الذي سيتم إسكاتُه",
                           remove="لاعب يخرج من الجولة", first="من يبدأ الحديث", last="من ينهي الحديث")
    async def king_order(self, i: discord.Interaction, silence1: discord.Member, silence2: discord.Member,
                         remove: discord.Member, first: discord.Member, last: discord.Member):
        game = self._king(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if i.user.id != game.king_id:
            return await i.response.send_message("هذا الأمر مخصص للملك الحالي.", ephemeral=True)
        for k in (f"silence:{silence1.id}", f"silence:{silence2.id}", f"removed:{remove.id}"):
            game.used.add(f"{k}:{game.round_no}")
        await i.response.send_message(
            f"📜 **أوامر الملك – الجولة {game.round_no}**\n"
            f"🔇 الصامتان: {silence1.mention} و{silence2.mention}\n🚪 خارج الجولة: {remove.mention}\n"
            f"🎙️ يبدأ الحديث: {first.mention}\n🏁 ينتهي الحديث: {last.mention}\nيبدأ النقاش الآن وفق ترتيب الملك.")

    @king.command(name="vote", description="صوّت في لعبة الملك")
    async def king_vote(self, i: discord.Interaction, candidate: discord.Member):
        game = self._king(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if i.user.id not in game.players or candidate.id not in game.players:
            return await i.response.send_message("هذا التصويت للاعبين فقط.", ephemeral=True)
        game.votes[i.user.id] = candidate.id
        await i.response.send_message("تم تسجيل صوتك.", ephemeral=True)
        if len(game.votes) >= len(game.players):
            totals: dict[int, int] = {}
            for voter, target in game.votes.items():
                totals[target] = totals.get(target, 0) + (2 if game.roles.get(voter) == "الرحال" else 1)
            winner = max(totals, key=totals.get)
            game.roles[game.king_id] = "مواطن"
            game.roles[winner] = "ملك"
            game.king_id = winner
            game.round_no += 1
            game.votes.clear()
            await i.channel.send(f"👑 نتيجة التصويت: <@{winner}> أصبح الملك الجديد!\n"
                                 "على الملك الجديد اختيار الأمير والحارس والوزير عبر `/king pick`.")

    @king.command(name="status", description="اعرض حالة لعبة الملك")
    async def king_status(self, i: discord.Interaction):
        game = self._king(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        await i.response.send_message(f"👑 الملك الحالي: <@{game.king_id}>\n"
                                      f"الجولة: **{game.round_no}** | الأصوات: **{len(game.votes)}**\nالأدوار سرية.")

    @king.command(name="reveal", description="للرحال: اسأل البوت عن بطاقة لاعب")
    async def king_reveal(self, i: discord.Interaction, player: discord.Member):
        game = self._king(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if game.roles.get(i.user.id) != "الرحال":
            return await i.response.send_message("هذا الأمر للرحال فقط.", ephemeral=True)
        key = f"reveal:{game.round_no}"
        if key in game.used:
            return await i.response.send_message("سألت هذه الجولة بالفعل.", ephemeral=True)
        game.used.add(key)
        await i.response.send_message(f"🃏 بطاقة {player.mention}: **{game.roles.get(player.id, 'غير معروف')}**", ephemeral=True)

    @king.command(name="pick", description="للملك: اختر الأمير والحارس والوزير")
    async def king_pick(self, i: discord.Interaction, prince: discord.Member, guard: discord.Member, vizier: discord.Member):
        game = self._king(i)
        if not game:
            return await i.response.send_message("لا توجد لعبة ملك نشطة.", ephemeral=True)
        if i.user.id != game.king_id:
            return await i.response.send_message("هذا الأمر للملك الحالي.", ephemeral=True)
        picks = [prince, guard, vizier]
        if len({m.id for m in picks}) != 3 or any(m.id not in game.players or m.id == game.king_id for m in picks):
            return await i.response.send_message("اختر ثلاثة لاعبين مختلفين غير الملك.", ephemeral=True)
        await i.response.send_message(
            f"👑 الملك عيّن: الأمير {prince.mention}، الحارس {guard.mention}، الوزير {vizier.mention}.")


async def setup(bot: commands.Bot):
    await bot.add_cog(MarcusGames(bot))
