import os, re, random, asyncio, time
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True


class Bot(commands.Bot):
    async def setup_hook(self):
        await self.load_extension("murder")
        await self.load_extension("marcus_games")
        await self.load_extension("music")
        await self.load_extension("diag")
        await self.load_extension("godfather")
        await self.load_extension("voice")
        await self.tree.sync() 
       


bot = Bot(command_prefix="!", intents=intents)
sessions = {}  # channel_id -> Session
bot.sessions = sessions
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


@bot.event
async def on_ready():
    print(f"Discord bot online: {bot.user} ({bot.user.id})")
    print(f"Connected to {len(bot.guilds)} server(s)")
    guild_id = os.getenv("DISCORD_GUILD_ID", "").strip()
    if guild_id:
        try:
            guild = discord.Object(id=int(guild_id))
            await bot.tree.sync(guild=guild)
            print(f"Slash commands synced to guild {guild_id}")
        except (TypeError, ValueError):
            print("DISCORD_GUILD_ID must contain a numeric server ID")


def norm(s):
    s = s.translate(AR).strip().lower()
    s = re.sub("[\u064B-\u0652\u0640]", "", s)
    return re.sub("[أإآ]", "ا", s).replace("ة", "ه").replace("ى", "ي")


def emb(t, d, c=0x5865F2):
    return discord.Embed(title=t, description=d, color=c)


# ---------------- بنوك الأسئلة ----------------
WORDS = ["مدرسة", "سيارة", "طائرة", "مكتبة", "حاسوب", "شجرة", "صحراء", "قهوة", "مطار", "جامعة", "نخلة", "مستشفى"]
PHRASES = ["القهوة العربية تجمع الأحبة", "من جد وجد ومن زرع حصد", "الوقت أثمن ما يملكه الإنسان", "العلم نور والجهل ظلام"]
TRIVIA = [("كم عدد أضلاع المسدس؟", ["6", "ستة"]), ("ما أكبر كوكب في المجموعة الشمسية؟", ["المشتري"]),
          ("ما أسرع حيوان بري؟", ["الفهد", "فهد"]), ("كم عدد حروف اللغة العربية؟", ["28"]),
          ("ما أكبر محيط في العالم؟", ["الهادي", "الهادئ"]), ("كم عدد أيام السنة الكبيسة؟", ["366"]),
          ("ما الغاز الذي نتنفسه ليبقينا أحياء؟", ["الاكسجين", "اكسجين"])]
CAP = {"فرنسا": "باريس", "اليابان": "طوكيو", "مصر": "القاهرة", "تركيا": "أنقرة", "إيطاليا": "روما",
       "ألمانيا": "برلين", "الأردن": "عمان", "المغرب": "الرباط", "كندا": "أوتاوا", "الإمارات": "أبوظبي", "السودان": "الخرطوم"}
PROV = [("الصديق وقت ...", ["الضيق"]), ("من جد ...", ["وجد"]), ("العلم في الصغر كالنقش على ...", ["الحجر"]),
        ("خير الكلام ما قل و ...", ["دل"]), ("اطلب العلم من المهد إلى ...", ["اللحد"]), ("القناعة ... لا يفنى", ["كنز"])]
ODD = [("تفاح موز برتقال **كرسي**؟ اكتب الدخيل من: تفاح، موز، برتقال، كرسي", ["كرسي"]),
       ("اكتب الدخيل من: قطة، كلب، أسد، طاولة", ["طاولة"]), ("اكتب الدخيل من: سيارة، طائرة، قطار، موز", ["موز"]),
       ("اكتب الدخيل من: قلم، مسطرة، دفتر، بطيخ", ["بطيخ"]), ("اكتب الدخيل من: عين، أذن، أنف، حذاء", ["حذاء"])]
ANT = [("عكس كبير", ["صغير"]), ("عكس سريع", ["بطيء", "بطيئ"]), ("عكس حار", ["بارد"]),
       ("عكس طويل", ["قصير"]), ("عكس نهار", ["ليل"]), ("عكس غني", ["فقير"])]
TF = [("الشمس نجم", True), ("للعنكبوت 6 أرجل", False), ("الخفاش طائر", False), ("القلب يضخ الدم", True),
      ("المريخ يسمى الكوكب الأحمر", True), ("عدد أيام الأسبوع 8", False), ("الضوء أسرع من الصوت", True)]
BEATS = {"🪨": "✂️", "✂️": "📄", "📄": "🪨"}


def bank(b):
    q, a = random.choice(b)
    return {"q": q, "a": a, "t": 20}


def g_typing():
    s = random.choice(PHRASES)
    return {"q": "اكتب الجملة بأسرع ما تقدر:\n**" + s.replace(" ", "\u200b \u200b") + "**", "a": [s], "t": 25}


def g_math():
    a, b, op = random.randint(11, 60), random.randint(3, 15), random.choice("+-*")
    r = {"+": a + b, "-": a - b, "*": a * b}[op]
    return {"q": f"احسب: `{a} {op.replace('*', '×')} {b}`", "a": [str(r)], "t": 20}


def g_scr():
    w = random.choice(WORDS); l = list(w)
    while "".join(l) == w:
        random.shuffle(l)
    return {"q": "رتّب الحروف لتكوّن كلمة:\n**" + " - ".join(l) + "**", "a": [w], "t": 25}


def g_count():
    n = random.randint(5, 14); l = ["⭐"] * n + ["🌙"] * random.randint(4, 10); random.shuffle(l)
    return {"q": "كم عدد ⭐ ؟\n" + "".join(l), "a": [str(n)], "t": 20}


def g_cap():
    c, a = random.choice(list(CAP.items()))
    return {"q": f"ما عاصمة {c}؟", "a": [a], "t": 20}


def g_seq():
    a = random.randint(1, 9)
    if random.random() < .5:
        d = random.randint(2, 9); s = [a + d * k for k in range(5)]
    else:
        r = random.choice([2, 3]); s = [a * r ** k for k in range(5)]
    return {"q": "ما الرقم التالي؟\n`" + " , ".join(map(str, s[:4])) + " , ❓`", "a": [str(s[4])], "t": 25}


def g_mem():
    n = "".join(random.choices("123456789", k=5))
    return {"q": f"احفظ الرقم (يختفي بعد 4 ثواني):\n# {n}", "a": [n], "t": 15, "hide": 4}


def g_guess():
    n = random.randint(1, 50)
    return {"q": "خمّنت رقم بين 1 و 50 🔢\n⬆️ = الرقم أكبر ، ⬇️ = أصغر", "a": [str(n)], "guess": n, "t": 45}


def g_tf():
    q, a = random.choice(TF)
    return {"mode": "tf", "q": f"صح أم خطأ؟\n**{q}**", "opts": [("✅ صح", True), ("❌ خطأ", False)], "ans": a, "t": 10}


def g_rps():
    return {"mode": "rps", "q": "حجر ورقة مقص ضد البوت! من يغلبه ياخذ نقطة", "opts": [(e, e) for e in BEATS], "t": 10}


def g_react():
    return {"mode": "react", "q": "استعد ⚡ أول من يضغط الزر يفوز!", "opts": [("اضغط!", "x")], "t": 6}


# key: (emoji, الاسم, النوع, المولّد, الشرح)
GAMES = {
    "typing": ("⌨️", "سرعة الكتابة", "txt", g_typing, "اكتب الجملة المعروضة بأسرع ما تقدر (النسخ واللصق ما يمشي!)."),
    "math": ("➗", "حساب سريع", "txt", g_math, "حل العملية الحسابية قبل الكل."),
    "scramble": ("🔤", "رتّب الحروف", "txt", g_scr, "حروف كلمة مخلوطة، رتّبها واكتب الكلمة."),
    "count": ("🔢", "عدّ الإيموجي", "txt", g_count, "عدّ عدد النجوم ⭐ بين الإيموجيات."),
    "trivia": ("🧠", "ثقافة عامة", "txt", lambda: bank(TRIVIA), "سؤال معلومات عامة، أول إجابة صحيحة تفوز."),
    "capital": ("🌍", "عواصم", "txt", g_cap, "اكتب عاصمة الدولة المعروضة."),
    "proverb": ("📜", "أكمل المثل", "txt", lambda: bank(PROV), "أكمل الكلمة الناقصة في المثل."),
    "odd": ("🕵️", "الدخيل", "txt", lambda: bank(ODD), "اكتب الكلمة الدخيلة بين المجموعة."),
    "antonym": ("↔️", "العكس", "txt", lambda: bank(ANT), "اكتب عكس الكلمة."),
    "seq": ("📈", "تكملة الأرقام", "txt", g_seq, "اكتشف النمط واكتب الرقم التالي."),
    "memory": ("💾", "الذاكرة", "txt", g_mem, "احفظ الرقم قبل ما يختفي ثم اكتبه."),
    "guess": ("🎯", "خمّن الرقم", "txt", g_guess, "خمّن الرقم السري، والبوت يلمّح ⬆️⬇️."),
    "tf": ("✅", "صح أو خطأ", "btn", g_tf, "اضغط صح أو خطأ، كل إجابة صحيحة = نقطة."),
    "rps": ("✂️", "حجر ورقة مقص", "btn", g_rps, "اختر ضد البوت، لو غلبته تاخذ نقطة."),
    "react": ("⚡", "سرعة الضغط", "btn", g_react, "ينتظر البوت وقت عشوائي ثم يظهر زر، أسرع ضغطة تاخذ 3 نقاط."),
}


# ---------------- الجلسة والنقاط ----------------
class Session:
    def __init__(s, channel, host, game, rounds, voice):
        s.channel, s.host, s.game, s.rounds, s.voice = channel, host, game, rounds, voice
        s.players, s.cur, s.stop = {}, None, False


def add(s, user):
    s.players.setdefault(user.id, {"m": user, "score": 0, "ok": 0})


def award(s, uid, pts):
    s.players[uid]["score"] += pts
    s.players[uid]["ok"] += 1


def board(s, final=False):
    rk = sorted(s.players.values(), key=lambda p: (-p["score"], -p["ok"]))
    if not rk:
        return "ما شارك أحد 😅"
    top, medals, out = rk[0]["score"], ["🥇", "🥈", "🥉"], []
    for k, p in enumerate(rk):
        tag = (" — 🏆 **فاز**" if p["score"] == top and top > 0 else " — ❌ خسر") if final else ""
        out.append(f"{medals[k] if k < 3 else '▫️'} {p['m'].mention} : **{p['score']}** نقطة | صحيح: {p['ok']}{tag}")
    return "\n".join(out)


# ---------------- الصلاحيات والتحكم ----------------
def is_mod(i):
    p, s = i.user.guild_permissions, sessions.get(i.channel_id)
    return p.administrator or p.mute_members or p.manage_channels or bool(s and s.host.id == i.user.id)


async def deny(i):
    await i.response.send_message("هذا الأمر للمشرفين أو منظم اللعبة فقط 🚫", ephemeral=True)


async def do_mute(i, state):
    if not is_mod(i):
        return await deny(i)
    s = sessions.get(i.channel_id)
    vc = s.voice if s and s.voice else (i.user.voice.channel if i.user.voice else None)
    if not vc:
        return await i.response.send_message("ادخل روم صوتي أولاً 🎙️", ephemeral=True)
    n = 0
    for m in vc.members:
        if m.bot or m.id == i.user.id:
            continue
        try:
            await m.edit(mute=state); n += 1
        except discord.HTTPException:
            pass
    await i.response.send_message(f"{'🔇 تم كتم' if state else '🔊 تم فك الكتم عن'} {n} شخص في {vc.mention}")


async def do_lock(i, lock):
    if not is_mod(i):
        return await deny(i)
    ch, s = i.channel, sessions.get(i.channel_id)
    ow = ch.overwrites_for(i.guild.default_role)
    ow.send_messages = False if lock else None
    await ch.set_permissions(i.guild.default_role, overwrite=ow)
    allowed = [i.user] + ([p["m"] for p in s.players.values()] if s else [])
    for m in allowed:  # اللاعبون والمنظم يقدرون يكتبون أثناء القفل
        await ch.set_permissions(m, send_messages=True if lock else None)
    await i.response.send_message("🔒 تم قفل الشات (اللاعبون فقط يقدرون يكتبون)" if lock else "🔓 تم فتح الشات")


class Panel(discord.ui.View):
    def __init__(s):
        super().__init__(timeout=None)

    @discord.ui.button(label="كتم الكل", emoji="🔇", style=discord.ButtonStyle.danger)
    async def a(s, i, b): await do_mute(i, True)

    @discord.ui.button(label="فك الكتم", emoji="🔊", style=discord.ButtonStyle.success)
    async def b(s, i, b): await do_mute(i, False)

    @discord.ui.button(label="قفل الشات", emoji="🔒", style=discord.ButtonStyle.danger)
    async def c(s, i, b): await do_lock(i, True)

    @discord.ui.button(label="فتح الشات", emoji="🔓", style=discord.ButtonStyle.success)
    async def d(s, i, b): await do_lock(i, False)


# ---------------- اللوبي والتشغيل ----------------
class Lobby(discord.ui.View):
    def __init__(s, sess):
        super().__init__(timeout=300)
        s.sess, s.go, s.cancel = sess, asyncio.Event(), False

    @discord.ui.button(label="انضمام", emoji="✋", style=discord.ButtonStyle.primary)
    async def join(s, i, b):
        add(s.sess, i.user)
        await i.response.send_message(f"انضممت ✅ ({len(s.sess.players)} لاعب)", ephemeral=True)

    @discord.ui.button(label="ابدأ", emoji="▶️", style=discord.ButtonStyle.success)
    async def start(s, i, b):
        if not is_mod(i): return await deny(i)
        await i.response.defer(); s.go.set()

    @discord.ui.button(label="إلغاء", emoji="✖️", style=discord.ButtonStyle.secondary)
    async def stop_(s, i, b):
        if not is_mod(i): return await deny(i)
        s.cancel = True; await i.response.defer(); s.go.set()


class Choice(discord.ui.View):
    def __init__(s, sess, opts):
        super().__init__(timeout=None)
        s.sess, s.picks, s.ev, s.t0 = sess, {}, asyncio.Event(), time.monotonic()
        for label, val in opts:
            btn = discord.ui.Button(label=label, style=discord.ButtonStyle.primary)
            btn.callback = s.mk(val); s.add_item(btn)

    def mk(s, val):
        async def cb(i):
            if i.user.id in s.picks:
                return await i.response.send_message("اخترت من قبل 😉", ephemeral=True)
            add(s.sess, i.user)
            s.picks[i.user.id] = (val, time.monotonic() - s.t0); s.ev.set()
            await i.response.send_message("تم تسجيل اختيارك ✅", ephemeral=True)
        return cb


async def play_text(s, g, n):
    r, ti = g[3](), f"{g[0]} الجولة {n}/{s.rounds}"
    m = await s.channel.send(embed=emb(ti, r["q"]))
    if r.get("hide"):
        await asyncio.sleep(r["hide"]); await m.edit(embed=emb(ti, "❓ اكتب الرقم اللي شفته!"))
    s.cur = {"ans": {norm(a) for a in r["a"]}, "guess": r.get("guess"), "won": False, "t0": time.monotonic(), "ev": asyncio.Event()}
    try:
        await asyncio.wait_for(s.cur["ev"].wait(), r["t"])
    except asyncio.TimeoutError:
        await s.channel.send(f"⏰ انتهى الوقت! الإجابة: **{r['a'][0]}**")
    s.cur = None


async def play_btn(s, g, n):
    r, ti, ch = g[3](), f"{g[0]} الجولة {n}/{s.rounds}", s.channel
    v = Choice(s, r["opts"])
    if r["mode"] == "react":
        m = await ch.send(embed=emb(ti, r["q"])); await asyncio.sleep(random.uniform(3, 8))
        v.t0 = time.monotonic(); await m.edit(embed=emb(ti, "🔥 اضغط الآن!"), view=v)
        try:
            await asyncio.wait_for(v.ev.wait(), r["t"])
        except asyncio.TimeoutError:
            pass
    else:
        m = await ch.send(embed=emb(ti, r["q"]), view=v); await asyncio.sleep(r["t"])
    v.stop(); await m.edit(view=None)
    ment = lambda ids: " ".join(f"<@{u}>" for u in ids) or "لا أحد"
    if r["mode"] == "react":
        if not v.picks: return await ch.send("ما أحد ضغط 😴")
        u, (_, dt) = min(v.picks.items(), key=lambda x: x[1][1]); award(s, u, 3)
        await ch.send(f"⚡ <@{u}> الأسرع! +3 نقاط")
    elif r["mode"] == "tf":
        w = [u for u, (x, _) in v.picks.items() if x == r["ans"]]
        for u in w: award(s, u, 1)
        await ch.send(f"الإجابة: **{'صح' if r['ans'] else 'خطأ'}**\n✅ أصاب: {ment(w)}")
    else:
        b = random.choice(list(BEATS))
        w = [u for u, (x, _) in v.picks.items() if BEATS[x] == b]
        d = [u for u, (x, _) in v.picks.items() if x == b]
        for u in w: award(s, u, 1)
        await ch.send(f"البوت اختار {b}\n🏆 غلبوه: {ment(w)}\n🤝 تعادل: {ment(d)}")


async def run(s):
    g = GAMES[s.game]
    for n in range(1, s.rounds + 1):
        if s.stop: break
        await (play_btn if g[2] == "btn" else play_text)(s, g, n)
        if n < s.rounds and not s.stop:
            await s.channel.send(embed=emb("📊 الترتيب الحالي", board(s), 0x2ECC71)); await asyncio.sleep(3)
    e = emb(f"🏁 نتائج {g[0]} {g[1]}", board(s, True), 0xF1C40F)
    e.set_footer(text=f"عدد اللاعبين: {len(s.players)} | الجولات: {s.rounds}")
    await s.channel.send(embed=e)
    sessions.pop(s.channel.id, None)


async def start_lobby(i, key, rounds):
    if i.channel_id in sessions:
        return await i.response.send_message("فيه لعبة شغّالة في هذا الشات ⚠️", ephemeral=True)
    g, vc = GAMES[key], (i.user.voice.channel if i.user.voice else None)
    s = Session(i.channel, i.user, key, rounds, vc); sessions[i.channel_id] = s; add(s, i.user)
    v = Lobby(s)
    d = (f"{g[4]}\n\n🔁 الجولات: **{rounds}**\n🎙️ الروم الصوتي: {vc.mention if vc else 'غير محدد'}"
         "\n\nاضغط **انضمام** (أو اكتب الإجابة مباشرة)، والمنظم يضغط **ابدأ**.\n💡 لاعبو الروم الصوتي ينضمون تلقائياً.")
    await i.response.send_message(embed=emb(f"{g[0]} {g[1]}", d), view=v)
    await i.followup.send("🎛️ لوحة التحكم:", view=Panel())
    try:
        await asyncio.wait_for(v.go.wait(), 300)
    except asyncio.TimeoutError:
        v.cancel = True
    if v.cancel:
        sessions.pop(i.channel_id, None); return await i.channel.send("تم إلغاء اللعبة ❌")
    if vc:
        for m in vc.members:
            if not m.bot: add(s, m)
    await i.channel.send(f"🎮 تبدأ اللعبة بعد 3 ثواني! اللاعبون: {' '.join(p['m'].mention for p in s.players.values())}")
    await asyncio.sleep(3)
    await run(s)


@bot.event
async def on_message(m):
    if m.author.bot or not m.guild: return
    s = sessions.get(m.channel.id)
    if not s or not s.cur or s.cur["won"]: return
    c, t = s.cur, norm(m.content)
    if t in c["ans"]:
        c["won"] = True; add(s, m.author)
        dt = time.monotonic() - c["t0"]; pts = 3 if dt < 5 else 2 if dt < 10 else 1
        award(s, m.author.id, pts)
        await m.add_reaction("✅")
        await s.channel.send(f"🎉 {m.author.mention} أجاب صح! **+{pts}** ({dt:.1f} ث)")
        c["ev"].set()
    elif c["guess"] and t.isdigit():
        await m.add_reaction("⬆️" if int(t) < c["guess"] else "⬇️")


# ---------------- الأوامر ----------------
class GamesView(discord.ui.View):
    def __init__(s):
        super().__init__(timeout=300)
        s.sel = discord.ui.Select(placeholder="اختر لعبة وابدأها 🎮", options=[
            discord.SelectOption(label=g[1], value=k, emoji=g[0]) for k, g in GAMES.items()])
        s.sel.callback = s.cb; s.add_item(s.sel)

    async def cb(s, i): await start_lobby(i, s.sel.values[0], 5)


@bot.tree.command(name="games", description="عرض الـ15 لعبة مع شرحها")
async def games(i: discord.Interaction):
    d = "\n".join(f"{g[0]} **{g[1]}** — {g[4]}" for g in GAMES.values())
    await i.response.send_message(embed=emb("🎮 الألعاب المتاحة (15)", d), view=GamesView())


@bot.tree.command(name="play", description="ابدأ لعبة")
@app_commands.choices(game=[app_commands.Choice(name=g[1], value=k) for k, g in GAMES.items()])
async def play(i: discord.Interaction, game: app_commands.Choice[str], rounds: app_commands.Range[int, 1, 15] = 5):
    await start_lobby(i, game.value, rounds)


MG_GAMES = [
    ("word_hint", "🎭 تحدي التلميحات"), ("story", "📖 قصة رقم عشوائي"), ("anime_quiz", "🍥 أسئلة أنمي"),
    ("feud_general", "📝 لستة اللاعبين (عام)"), ("feud_anime", "📝 لستة اللاعبين (أنمي)"),
    ("detective", "🕵️ المحقق والقضية"), ("hotel13", "🏨 الفندق رقم 13"), ("among", "🔎 المجرم بيننا"),
    ("court", "⚖️ محكمة ون بيس"), ("crime", "🚔 كشف المجرم"), ("king", "👑 لعبة الملك"),
]


@bot.tree.command(name="game", description="قائمة ألعاب ماركوس")
@app_commands.choices(game=[app_commands.Choice(name=n, value=k) for k, n in MG_GAMES])
async def game(i: discord.Interaction, game: app_commands.Choice[str]):
    cog = bot.get_cog("MarcusGames")
    if not cog:
        return await i.response.send_message("ألعاب ماركوس غير محمّلة", ephemeral=True)
    await cog.start(i, game.value)


@bot.tree.command(name="stop", description="إيقاف اللعبة الحالية")
async def stop(i: discord.Interaction):
    s = sessions.get(i.channel_id)
    if not s: return await i.response.send_message("ما فيه لعبة", ephemeral=True)
    if not is_mod(i): return await deny(i)
    s.stop = True
    if getattr(s, "game", "") == "marcus": s.done.set()
    if s.cur: s.cur["ev"].set()
    await i.response.send_message("⏹️ بتتوقف اللعبة بعد الجولة الحالية وتطلع النتائج")


@bot.tree.command(name="scores", description="النقاط الحالية")
async def scores(i: discord.Interaction):
    s = sessions.get(i.channel_id)
    await i.response.send_message(embed=emb("📊 النقاط", board(s))) if s else await i.response.send_message("ما فيه لعبة", ephemeral=True)


@bot.tree.command(name="panel", description="لوحة التحكم (كتم/قفل)")
async def panel(i: discord.Interaction):
    await i.response.send_message("🎛️ لوحة التحكم:", view=Panel())


@bot.tree.command(name="mute_all", description="كتم كل من في الروم الصوتي")
async def mute_all(i: discord.Interaction): await do_mute(i, True)


@bot.tree.command(name="unmute_all", description="فك الكتم عن الكل")
async def unmute_all(i: discord.Interaction): await do_mute(i, False)


@bot.tree.command(name="mute", description="كتم شخص في الروم الصوتي")
async def mute(i: discord.Interaction, member: discord.Member):
    if not is_mod(i): return await deny(i)
    try:
        await member.edit(mute=True); await i.response.send_message(f"🔇 تم كتم {member.mention}")
    except discord.HTTPException:
        await i.response.send_message("ما قدرت، تأكد إنه في روم صوتي وعندي صلاحية الكتم", ephemeral=True)


@bot.tree.command(name="unmute", description="فك الكتم عن شخص")
async def unmute(i: discord.Interaction, member: discord.Member):
    if not is_mod(i): return await deny(i)
    try:
        await member.edit(mute=False); await i.response.send_message(f"🔊 تم فك الكتم عن {member.mention}")
    except discord.HTTPException:
        await i.response.send_message("ما قدرت، تأكد إنه في روم صوتي", ephemeral=True)


@bot.tree.command(name="lock", description="قفل الشات")
async def lock(i: discord.Interaction): await do_lock(i, True)


@bot.tree.command(name="unlock", description="فتح الشات")
async def unlock(i: discord.Interaction): await do_lock(i, False)


token = os.getenv("DISCORD_TOKEN", "").strip()
if not token:
    raise RuntimeError(
        "DISCORD_TOKEN is missing. Add it to the deployment environment variables "
        "using the Discord bot token."
    )

bot.run(token)
