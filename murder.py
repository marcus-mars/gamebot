import asyncio, random
import discord
from discord import app_commands
from discord.ext import commands

TURN, ASK, OPEN, PICK = 30, 20, 300, 120  # ثواني: دور اللاعب، نافذة الشارة، النقاش المفتوح، اختيار القاتل
ROLES = {"killer": "القاتل 🔪", "acc": "الشريك 🤝", "wit": "الشاهد 👁️", "inv": "محقق 🕵️"}
HINTS = [("w", 1), ("e", 1), ("w", 2), ("e", 2), ("w", 3), ("e", 3)]
LBL = {"w": "🩸 حالة الجثة", "e": "🔍 أثر بجانب الجثة"}
LOCS = ["المطبخ الفخم", "المكتبة القديمة", "المسبح الخلفي", "القبو المظلم", "سطح العمارة", "مرآب السيارات",
        "الفندق الفاخر", "حديقة المنزل", "المستودع المهجور", "غرفة النوم", "المطعم المغلق", "ورشة العمل"]


def _p(t):
    return [x.split("|") for x in t.strip().split("\n")]


# الاسم | تلميح غامض | تلميح أقرب | تلميح قريب جداً
WEAPONS = _p("""
سكين مطبخ|الجرح غائر|حواف الجرح حادة ونظيفة|أداة قاطعة بمقبض من المطبخ
مسدس|سقطت الجثة فجأة|سمع الجيران صوتاً عالياً|ثقب صغير ومقذوف معدني
حبل|علامات حول الرقبة|احمرار ممتد بشكل دائري|ألياف خشنة ملتفة حول العنق
سم|لا جروح ظاهرة|الشفاه مائلة للأزرق|مادة سامة في الشراب
مطرقة|رضوض في الرأس|كسر دائري الشكل|أداة ثقيلة برأس معدني
فأس|شق عميق وعريض|قطع بحافة ثقيلة|أداة حطّابين بنصل عريض
مقص|جروح صغيرة متقاربة|ثقبان متوازيان|أداة بنصلين تستخدم للخياطة
سيف|قطع طويل ونظيف|ضربة واسعة بحافة لامعة|سلاح قديم كان معلقاً على الجدار
مفك براغي|ثقب ضيق ومدور|طعنة بأداة رفيعة|أداة من صندوق العدة تفتح البراغي
مضرب بيسبول|ضربة قوية على الظهر|كدمات طولية عريضة|عصا رياضية خشبية
وسادة|الجثة بلا أي جرح|اختناق بأداة ناعمة|شيء ناعم من غرفة النوم
خنجر|طعنة قصيرة ودقيقة|نصل منحني وثمين|سلاح تقليدي مزخرف
قوس وسهم|جرح اخترق الجسد|ثقب نفذ من الأمام للخلف|سهم أطلق من مسافة
مزهرية ثقيلة|ضربة من الأعلى|شظايا ناعمة حول الرأس|قطعة زينة خزفية انكسرت
شمعدان معدني|رضّ في الرأس|أداة ثقيلة وعليها شمع|قطعة إضاءة قديمة
سلك كهرباء|علامة خطية على الرقبة|الأداة مرنة وطويلة|سلك من مقبس الحائط
حقنة|وخزة صغيرة بالذراع|نقطة ثقب دقيقة جداً|أداة طبية بداخلها سائل
زجاجة مكسورة|جروح متعددة غير منتظمة|حواف مسننة|بقايا زجاج أخضر
سيارة|كدمات في كل الجسد|آثار إطارات على الأرض|دهس بمركبة
غاز سام|لا جروح ولا دماء|رائحة نفاذة في الغرفة|تسريب من أنبوب المطبخ
عصا|ضربة على الساق|كدم طويل ونحيف|قطعة خشب طويلة
مفتاح ربط|ضربة قوية على الفك|كسر بسبب أداة معدنية ثقيلة|أداة سباكة
حجر|رضّ دائري غير منتظم|أداة طبيعية وخشنة|حجر ثقيل من الحديقة
منشار|قطع غير مستو|حواف مسننة وطويلة|أداة نجارة
كيس بلاستيك|اختناق بلا علامات|أداة خفيفة وشفافة|كيس من المطبخ
مطواة|جرح قصير في الجنب|أداة صغيرة تُطوى|نصل يُخبّأ في الجيب
رمح|ثقب عميق ومائل|أداة طويلة|سلاح طويل برأس معدني
مكواة|حروق وكدمات|أثر حراري على الجلد|أداة منزلية للملابس
كرسي|كدمات واسعة|شظايا خشب على الأرض|قطعة أثاث ثقيلة
ماء مغلي|حروق على الجلد|بخار قريب من الجثة|سائل ساخن من الغلاية
نار|رائحة دخان|جثة متفحمة جزئياً|حريق في الغرفة
سلسلة حديد|علامات متكررة على الظهر|حلقات معدنية مطبوعة على الجلد|أداة معدنية متعددة الحلقات
دمبل|رضّ ثقيل في الصدر|أداة رياضية مدورة|وزن حديدي من النادي
ثعبان سام|لدغتان صغيرتان|تورم حول الجرح|حيوان زاحف
بندقية صيد|ثقوب متعددة صغيرة|حبيبات معدنية منتشرة|سلاح صيد طويل
قضيب حديد|ضربات قوية متعددة|أداة معدنية طويلة وثقيلة|قطعة حديد من ورشة بناء
إغراق|الجثة مبللة بالكامل|ماء في الرئتين|الجريمة بمسبح أو حوض
صدمة كهربائية|حروق بسيطة في اليد|علامات دخول الشحنة|تيار كهربائي من جهاز
مشرط|جرح رفيع ودقيق جداً|أداة جراحية حادة|أداة من أدوات الأطباء
عصا غولف|ضربة قوية على الرأس|رأس معدني مائل|أداة رياضة من الملعب
""")

EVID = _p("""
بصمات أصابع|أثر على سطح قريب|خطوط دقيقة على سطح أملس|علامات جلد لأصابع
خصلة شعر|شيء خفيف ملقى|خيوط طويلة رفيعة|شعر مقطوع من رأس
بقعة دم|لطخة صغيرة|لون داكن على الأرض|دم ليس للضحية
آثار أقدام طينية|علامات على الأرضية|بقايا تراب داخل الغرفة|خطوات متسخة بالطين
عطر نفاذ|رائحة غريبة في الغرفة|رائحة زهور قوية|عطر فاخر
قطعة قماش ممزقة|شيء ناعم عالق بالأثاث|قطعة ملونة|جزء من ثوب
زر قميص|جسم صغير مستدير|شيء ملقى قرب اليد|قطعة انقطعت من الملابس
عقب سيجارة|بقايا رماد|شيء قصير محروق|بقايا تبغ
كوب قهوة|رائحة مشروب ساخن|كوب غير مكتمل|كوب عليه بقايا قهوة
رسالة مكتوبة|ورقة صغيرة|كلمات بخط اليد|ورقة عليها تهديد
مفتاح|معدن لامع|قطعة صغيرة بأسنان|مفتاح باب
نظارة|زجاج مكسور|إطار رفيع|عدسات متشققة
ساعة مكسورة|زجاج دائري صغير|توقف الزمن عند رقم محدد|ساعة وقفت وقت الجريمة
خاتم|بريق خفيف|حلقة معدنية|خاتم ثمين
قفاز جلدي|شيء بجانب اليد|مادة جلدية|قفاز فُقد من يد
هاتف محمول|ضوء خافت|جهاز بشاشة متشققة|هاتف عليه رسائل غير مقروءة
قلادة|سلسلة رفيعة|شيء ينقصه الإغلاق|قلادة مقطوعة
محفظة|جلد وأوراق|شيء مفتوح قرب الجثة|محفظة فارغة
ورقة نقدية ممزقة|قطعة ورق|نصف مال|نصف عملة ورقية
ريشة|شيء خفيف جداً|ألوان زاهية|ريشة من طائر
بقعة حبر|لطخة داكنة|سائل لا يشبه الدم|حبر قلم على اليد
رماد|مسحوق رمادي|بقايا شيء محروق|رماد ورق محروق
آثار ماء|أرضية رطبة|بقع على السجادة|قطرات من معطف مبلل
شعر مستعار|شيء مرمي بالقرب|خصلات اصطناعية|باروكة
بطاقة هوية|بطاقة صغيرة|صورة وبيانات|هوية باسم شخص
صورة ممزقة|جزء من ورقة لامعة|وجوه ممزقة|صورة نصف مفقودة
تذكرة سفر|ورقة مطبوعة|مواعيد ورحلات|تذكرة طيران
عملة معدنية|شيء رنان|قطعة صغيرة مستديرة|عملة قديمة
أظافر مكسورة|قطع صغيرة صلبة|آثار مقاومة|أظافر انكسرت في عراك
وشاح|شيء ناعم ملتف|مادة صوفية|وشاح ملون
حبوب دواء|أقراص صغيرة|علبة شبه فارغة|أدوية موصوفة
مظلة|شيء طويل مطوي|قماش وقضبان|مظلة مبللة
رمل|حبيبات ناعمة|أرضية خشنة|رمال من الشاطئ
زهرة ذابلة|ورود يابسة|بتلات متناثرة|وردة حمراء ذابلة
بقايا طعام|فتات متناثر|وجبة لم تكتمل|فتات خبز
كاميرا|عدسة مكسورة|جهاز يوثق الصور|كاميرا ما زالت تعمل
سماعة أذن|سلك رفيع|جهاز صوت|سماعة بلوتوث
مصباح مكسور|زجاج متناثر|ظلام في الغرفة|مصباح مكسور قرب الباب
بطارية|معدن أسطواني صغير|جسم يعمل بالطاقة|بطارية مفرغة
أحمر شفاه|لون على الطرف|أثر ناعم على الملابس|أحمر شفاه على الياقة
""")

RULES = ("🔎 كل لاعب عنده **4 أسلحة و4 أدلة** مكشوفة للكل، وكلكم محققون إلا:\n"
         "• **القاتل 🔪** يختار سراً سلاحاً ودليلاً من أوراقه.\n"
         "• **الشريك 🤝** (من 6 لاعبين) يعرف القاتل فقط ويحاول يثير الشك حوله.\n"
         "• **الشاهد 👁️** يعرف القاتل والشريك لكن ما يعرف مين فيهم القاتل.\n\n"
         "🔁 **6 جولات:** نقاش بالدور ← الطبيب الشرعي يسأل هل أحد يرمي شارته ← تلميح جديد.\n"
         "🏅 المحقق يتهم لاعباً + سلاحه + دليله، وإذا أخطأ **يطلع من اللعبة**.\n"
         "🎯 القاتل يرمي شارته على من يظنه **الشاهد**: لو أصاب فاز القاتل والشريك، وإذا أخطأ فاز المحققون.\n"
         "🗣️ بعد التلميحات الست: نقاش مفتوح 5 دقائق، وإذا ما انكشف القاتل يفوز هو والشريك.\n\n"
         "👥 من 4 إلى 10 لاعبين. اضغط **انضمام** (لاعبو الروم الصوتي ينضمون تلقائياً).")


def new_player(m):
    return {"m": m, "score": 0, "ok": 0, "role": "inv", "w": [], "e": [], "alive": True, "badge": True}


class MS:
    def __init__(s, channel, host, voice):
        s.channel, s.host, s.voice = channel, host, voice
        s.game, s.rounds, s.players, s.cur, s.stop = "murder", 6, {}, None, False
        s.done, s.threw, s.picked = asyncio.Event(), asyncio.Event(), asyncio.Event()
        s.lock, s.muted, s.final, s.order = asyncio.Lock(), set(), False, []
        s.killer = s.acc = s.wit = s.kw = s.ke = None

    def name(s, u):
        return s.players[u]["m"].display_name

    def good(s):
        return [u for u, p in s.players.items() if p["alive"] and p["role"] in ("inv", "wit")]


def is_mod(i, s):
    p = i.user.guild_permissions
    return p.administrator or p.mute_members or p.manage_channels or i.user.id == s.host.id


async def wait_any(evs, t):
    tasks = [asyncio.create_task(e.wait()) for e in evs]
    await asyncio.wait(tasks, timeout=t, return_when=asyncio.FIRST_COMPLETED)
    for x in tasks:
        x.cancel()


async def mute(s, u, state=True):
    try:
        await s.players[u]["m"].edit(mute=state)
        (s.muted.add if state else s.muted.discard)(u)
    except discord.HTTPException:
        pass


# ---------------- الواجهات ----------------
class MLobby(discord.ui.View):
    def __init__(s, sess):
        super().__init__(timeout=300)
        s.sess, s.go, s.cancel = sess, asyncio.Event(), False

    @discord.ui.button(label="انضمام", emoji="✋", style=discord.ButtonStyle.primary)
    async def join(s, i, b):
        P = s.sess.players
        if i.user.id not in P and len(P) >= 10:
            return await i.response.send_message("اللعبة ممتلئة (10 لاعبين)", ephemeral=True)
        P.setdefault(i.user.id, new_player(i.user))
        await i.response.send_message(f"انضممت ✅ ({len(P)} لاعب)", ephemeral=True)

    @discord.ui.button(label="ابدأ", emoji="▶️", style=discord.ButtonStyle.success)
    async def start(s, i, b):
        if not is_mod(i, s.sess):
            return await i.response.send_message("للمنظم فقط 🚫", ephemeral=True)
        await i.response.defer(); s.go.set()

    @discord.ui.button(label="إلغاء", emoji="✖️", style=discord.ButtonStyle.secondary)
    async def cancel_(s, i, b):
        if not is_mod(i, s.sess):
            return await i.response.send_message("للمنظم فقط 🚫", ephemeral=True)
        s.cancel = True; await i.response.defer(); s.go.set()


class RoleView(discord.ui.View):
    def __init__(s, sess):
        super().__init__(timeout=None); s.sess = sess

    @discord.ui.button(label="دوري", emoji="🎭", style=discord.ButtonStyle.primary)
    async def role(s, i, b):
        await role_press(i, s.sess)


class BadgeView(discord.ui.View):
    def __init__(s, sess):
        super().__init__(timeout=None); s.sess = sess

    @discord.ui.button(label="رمي الشارة", emoji="🏅", style=discord.ButtonStyle.danger)
    async def badge(s, i, b):
        await badge_press(i, s.sess)


class TurnView(BadgeView):
    def __init__(s, sess, uid):
        super().__init__(sess); s.uid, s.ev = uid, asyncio.Event()

    @discord.ui.button(label="انتهيت", emoji="✅", style=discord.ButtonStyle.success)
    async def fin(s, i, b):
        if i.user.id != s.uid and not is_mod(i, s.sess):
            return await i.response.send_message("مو دورك 😉", ephemeral=True)
        await i.response.defer(); s.ev.set()


def opts(items, names):
    return [discord.SelectOption(label=names[x][0], value=str(x)) for x in items]


class KillerPick(discord.ui.View):
    def __init__(s, sess):
        super().__init__(timeout=PICK)
        s.sess, s.w, s.e = sess, None, None
        p = sess.players[sess.killer]
        sw = discord.ui.Select(placeholder="🔪 اختر السلاح", options=opts(p["w"], WEAPONS))
        se = discord.ui.Select(placeholder="🔎 اختر الدليل", options=opts(p["e"], EVID))
        sw.callback, se.callback = s.cb(sw, "w"), s.cb(se, "e")
        s.add_item(sw); s.add_item(se)

    def cb(s, sel, k):
        async def f(i):
            setattr(s, k, int(sel.values[0]))
            if s.w is not None and s.e is not None and not s.sess.picked.is_set():
                s.sess.kw, s.sess.ke = s.w, s.e; s.sess.picked.set()
                return await i.response.edit_message(
                    content=f"تم الاختيار ✅ سلاحك: **{WEAPONS[s.w][0]}**، دليلك: **{EVID[s.e][0]}**", view=None)
            await i.response.defer()
        return f


class Accuse(discord.ui.View):
    def __init__(s, sess, uid):
        super().__init__(timeout=120)
        s.sess, s.uid, s.t, s.w, s.e = sess, uid, None, None, None
        o = [discord.SelectOption(label=p["m"].display_name[:90], value=str(u))
             for u, p in sess.players.items() if u != uid and p["alive"]]
        st = discord.ui.Select(placeholder="👤 اختر المتهم", options=o)
        st.callback = s.pick_t(st); s.add_item(st)

    def pick_t(s, st):
        async def f(i):
            s.t = int(st.values[0]); p = s.sess.players[s.t]; s.clear_items()
            sw = discord.ui.Select(placeholder="🔪 السلاح", options=opts(p["w"], WEAPONS))
            se = discord.ui.Select(placeholder="🔎 الدليل", options=opts(p["e"], EVID))
            ok = discord.ui.Button(label="تأكيد الاتهام", emoji="🏅", style=discord.ButtonStyle.danger)
            sw.callback, se.callback, ok.callback = s.pick(sw, "w"), s.pick(se, "e"), s.confirm
            for x in (sw, se, ok): s.add_item(x)
            await i.response.edit_message(content=f"اتهام **{p['m'].display_name}**: اختر السلاح والدليل ثم أكّد", view=s)
        return f

    def pick(s, sel, k):
        async def f(i):
            setattr(s, k, int(sel.values[0])); await i.response.defer()
        return f

    async def confirm(s, i):
        if s.w is None or s.e is None:
            return await i.response.send_message("اختر السلاح والدليل أولاً", ephemeral=True)
        await i.response.edit_message(content="🏅 تم رمي الشارة!", view=None); s.stop()
        await resolve(s.sess, i.user, s.t, s.w, s.e)


class WitPick(discord.ui.View):
    def __init__(s, sess, uid):
        super().__init__(timeout=120); s.sess, s.uid, s.t = sess, uid, None
        o = [discord.SelectOption(label=p["m"].display_name[:90], value=str(u)) for u, p in sess.players.items() if u != uid]
        st = discord.ui.Select(placeholder="👁️ من تظنه الشاهد؟", options=o)
        ok = discord.ui.Button(label="تأكيد", emoji="🎯", style=discord.ButtonStyle.danger)
        st.callback, ok.callback = s.pick(st), s.confirm
        s.add_item(st); s.add_item(ok)

    def pick(s, st):
        async def f(i):
            s.t = int(st.values[0]); await i.response.defer()
        return f

    async def confirm(s, i):
        if s.t is None:
            return await i.response.send_message("اختر لاعباً أولاً", ephemeral=True)
        await i.response.edit_message(content="🎯 تم رمي الشارة!", view=None); s.stop()
        await resolve_wit(s.sess, i.user, s.t)


# ---------------- منطق اللعبة ----------------
async def role_press(i, s):
    p = s.players.get(i.user.id)
    if not p:
        return await i.response.send_message("أنت مو لاعب في هذه اللعبة", ephemeral=True)
    r, nm = p["role"], s.name
    send = i.response.send_message
    if r == "killer":
        t = "أنت **القاتل** 🔪\n" + (f"شريكك: **{nm(s.acc)}** (ما يعرف سلاحك ولا دليلك)\n" if s.acc else "")
        if s.picked.is_set():
            return await send(t + f"اخترت: **{WEAPONS[s.kw][0]}** + **{EVID[s.ke][0]}**", ephemeral=True)
        return await send(t + "اختر سلاحك ودليلك من أوراقك (مرة واحدة فقط):", view=KillerPick(s), ephemeral=True)
    if r == "acc":
        t = f"أنت **الشريك** 🤝\nالقاتل هو **{nm(s.killer)}**. ما تعرف سلاحه ولا دليله، أثِر الشك على غيره!"
    elif r == "wit":
        ids = [s.killer] + ([s.acc] if s.acc else []); random.Random(s.killer).shuffle(ids)
        t = ("أنت **الشاهد** 👁️\nالقاتل والشريك هم: **" + "** و **".join(nm(u) for u in ids) +
             "** (ما تعرف مين فيهم القاتل)\nلا تنكشف قدام القاتل!" if s.acc else
             f"أنت **الشاهد** 👁️\nالقاتل هو **{nm(s.killer)}**. لا تنكشف قدامه!")
    else:
        t = "أنت **محقق** 🕵️\nاكتشف القاتل وسلاحه ودليله!"
    await send(t + f"\n🏅 الشارة: {'متاحة' if p['badge'] else 'مستخدمة'}", ephemeral=True)


async def badge_press(i, s):
    p, send = s.players.get(i.user.id), i.response.send_message
    if s.done.is_set(): return await send("اللعبة انتهت", ephemeral=True)
    if not p or not p["alive"]: return await send("ما تقدر ترمي شارة", ephemeral=True)
    if not p["badge"]: return await send("رميت شارتك من قبل 🏅", ephemeral=True)
    if not s.picked.is_set(): return await send("انتظر القاتل يختار", ephemeral=True)
    if p["role"] == "killer":
        await send("🎯 اختر من تظنه **الشاهد**:", view=WitPick(s, i.user.id), ephemeral=True)
    else:
        await send("🏅 اختر من تتهمه:", view=Accuse(s, i.user.id), ephemeral=True)


async def resolve(s, acc, tid, w, e):
    async with s.lock:
        p = s.players[acc.id]
        if s.done.is_set() or not p["alive"] or not p["badge"]: return
        p["badge"] = False
        await s.channel.send(f"🏅 {acc.mention} رمى شارته واتهم {s.players[tid]['m'].mention}!\n"
                             f"🔪 السلاح: **{WEAPONS[w][0]}** | 🔎 الدليل: **{EVID[e][0]}**")
        if tid == s.killer and w == s.kw and e == s.ke:
            await finish(s, "good", f"{acc.mention} كشف القاتل بالسلاح والدليل الصحيحين! 🎯")
        else:
            p["alive"] = False; await mute(s, acc.id)
            await s.channel.send(f"❌ اتهام خاطئ! {acc.mention} خرج من اللعبة 🚪")
            if not s.good(): await finish(s, "evil", "طلع كل المحققين من اللعبة! 😈")
        s.threw.set()


async def resolve_wit(s, killer, tid):
    async with s.lock:
        p = s.players[killer.id]
        if s.done.is_set() or not p["badge"]: return
        p["badge"] = False
        await s.channel.send(f"🎯 القاتل {killer.mention} يتهم {s.players[tid]['m'].mention} بأنه الشاهد!")
        if tid == s.wit: await finish(s, "evil", "القاتل كشف الشاهد! 😈")
        else: await finish(s, "good", "القاتل أخطأ، وما كان هو الشاهد! 🕵️")
        s.threw.set()


async def finish(s, side, why):
    if s.final: return
    s.final = True; s.done.set()
    win = {"good": ("inv", "wit"), "evil": ("killer", "acc")}.get(side, ())
    lines = []
    for p in sorted(s.players.values(), key=lambda p: p["role"] not in win):
        w = p["role"] in win
        if w: p["score"] += 3
        lines.append(f"{'🏆' if w else '❌'} {p['m'].mention} — {ROLES[p['role']]} — **{p['score']}** نقطة")
    head = {"good": "🕵️ فاز المحققون والشاهد", "evil": "😈 فاز القاتل والشريك"}.get(side, "⏹️ بدون فائزين")
    e = discord.Embed(title="🏁 انتهت اللعبة", description=f"**{head}**\n{why}", color=0xF1C40F)
    if s.kw is not None:
        e.add_field(name="🔪 الجريمة", value=f"القاتل: {s.players[s.killer]['m'].mention}\n"
                    f"السلاح: **{WEAPONS[s.kw][0]}** | الدليل: **{EVID[s.ke][0]}**", inline=False)
    e.add_field(name="النتائج", value="\n".join(lines), inline=False)
    await s.channel.send(embed=e)


async def discuss(s):
    msg = await s.channel.send("🎙️ بدأ النقاش بالدور...")
    for u in s.order:
        if s.done.is_set() or s.stop: break
        if not s.players[u]["alive"]: continue
        v = TurnView(s, u)
        await msg.edit(content=f"🎙️ دور {s.players[u]['m'].mention} — عندك {TURN} ثانية (تكلم في الروم أو اكتب بالشات)", view=v)
        await wait_any([v.ev, s.done], TURN); v.stop()
    await msg.edit(content="✅ انتهى النقاش بالدور.", view=None)


async def ask(s):
    while not (s.done.is_set() or s.stop):
        s.threw.clear(); v = BadgeView(s)
        m = await s.channel.send(f"🕵️ **الطبيب الشرعي:** هل أحد يبي يرمي شارته؟ ({ASK} ثانية)", view=v)
        await wait_any([s.threw, s.done], ASK); v.stop()
        await m.edit(view=None)
        if not s.threw.is_set(): return


async def run(s):
    ch, ids = s.channel, list(s.players)
    random.shuffle(ids); s.order = ids[:]
    n = len(ids)
    roles = ["killer", "wit"] + (["acc"] if n >= 6 else [])
    roles += ["inv"] * (n - len(roles)); random.shuffle(roles)
    ws, es = random.sample(range(len(WEAPONS)), 4 * n), random.sample(range(len(EVID)), 4 * n)
    for k, u in enumerate(ids):
        p = s.players[u]; p["role"], p["w"], p["e"] = roles[k], ws[4 * k:4 * k + 4], es[4 * k:4 * k + 4]
        if roles[k] == "killer": s.killer = u
        elif roles[k] == "acc": s.acc = u
        elif roles[k] == "wit": s.wit = u
    e = discord.Embed(title="🚨 جريمة قتل!", color=0xC0392B, description=(
        f"وُجدت جثة في **{random.choice(LOCS)}**.\nأنتم المحققون، والبوت هو **الطبيب الشرعي** 🧪\n"
        "🎭 اضغط **دوري** لتعرف دورك سراً. القاتل يختار سلاحه ودليله خلال دقيقتين.\n\n**الأوراق المكشوفة:**"))
    for u in ids:
        p = s.players[u]
        e.add_field(name=s.name(u), inline=False, value="🔪 " + " • ".join(WEAPONS[x][0] for x in p["w"]) +
                    "\n🔎 " + " • ".join(EVID[x][0] for x in p["e"]))
    await ch.send(embed=e, view=RoleView(s))
    try:
        await asyncio.wait_for(s.picked.wait(), PICK)
    except asyncio.TimeoutError:
        p = s.players[s.killer]; s.kw, s.ke = random.choice(p["w"]), random.choice(p["e"]); s.picked.set()
    await ch.send("🔒 القاتل اختار. تبدأ التحقيقات!")
    for r, (k, lv) in enumerate(HINTS):
        if s.done.is_set() or s.stop: break
        await ch.send(embed=discord.Embed(title=f"🔎 الجولة {r + 1}/6", description="النقاش بالدور بين المحققين", color=0x3498DB))
        await discuss(s)
        if s.done.is_set() or s.stop: break
        await ask(s)
        if s.done.is_set() or s.stop: break
        h = (WEAPONS[s.kw] if k == "w" else EVID[s.ke])[lv]
        await ch.send(embed=discord.Embed(title=f"🧪 تلميح الطبيب الشرعي ({r + 1}/6)",
                                          description=f"**{LBL[k]}:** {h}", color=0x9B59B6))
    if not (s.done.is_set() or s.stop):
        v = BadgeView(s)
        await ch.send(embed=discord.Embed(title="🗣️ نقاش مفتوح!", color=0xE67E22, description=(
            f"انتهت التلميحات الست. عندكم {OPEN // 60} دقائق بدون تلميحات، ومن يشك يرمي شارته.")), view=v)
        await wait_any([s.done], OPEN); v.stop()
    if not s.final:
        if s.stop: await finish(s, None, "تم إيقاف اللعبة.")
        else: await finish(s, "evil", "انتهى الوقت والقاتل ما انكشف ⏰")


class Murder(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="murder", description="لعبة من القاتل؟ 🔪 (4-10 لاعبين)")
    async def murder(self, i: discord.Interaction):
        sessions = self.bot.sessions
        if i.channel_id in sessions:
            return await i.response.send_message("فيه لعبة شغّالة في هذا الشات ⚠️", ephemeral=True)
        vc = i.user.voice.channel if i.user.voice else None
        ms = MS(i.channel, i.user, vc); sessions[i.channel_id] = ms
        ms.players[i.user.id] = new_player(i.user)
        v = MLobby(ms)
        await i.response.send_message(embed=discord.Embed(title="🔪 من القاتل؟", description=RULES, color=0xC0392B), view=v)
        try:
            await asyncio.wait_for(v.go.wait(), 300)
        except asyncio.TimeoutError:
            v.cancel = True
        try:
            if not v.cancel and vc:
                for m in vc.members:
                    if not m.bot and len(ms.players) < 10: ms.players.setdefault(m.id, new_player(m))
            if v.cancel or len(ms.players) < 4:
                return await i.channel.send("تم إلغاء اللعبة ❌" if v.cancel else "لازم 4 لاعبين على الأقل ❌")
            await run(ms)
        finally:
            sessions.pop(i.channel_id, None)
            for u in list(ms.muted): await mute(ms, u, False)


async def setup(bot):
    await bot.add_cog(Murder(bot))
