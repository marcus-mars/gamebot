"""كلام البوت في الروم الصوتي بالذكاء الاصطناعي (Gemini) بشخصية سانجي: /talk و /leave.
ملاحظة: الصوت صوت جاهز من Gemini بأسلوب سانجي، وليس صوت الشخصية الأصلي. البوت لا يسمع الروم، يقرأ ما يُكتب له."""
import asyncio
import base64
import io
import os
import re

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

KEY = os.getenv("GEMINI_API_KEY")
TEXT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
TTS_MODEL = os.getenv("TTS_MODEL", "gemini-3.8-flash-lite-tts")
VOICE = os.getenv("TTS_VOICE", "Algenib")  # صوت رجالي عميق وخشن قليلاً
MOTHER_ROLE = "ابو عابد"
STYLE = "Say this in Arabic with a deep, smooth, slightly raspy, cool and gallant young man's voice, calm and charming: "
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"

SANJI = ("أنت سانجي (فينسموك سانجي) طباخ طاقم قبعة القش في ون بيس، تتكلم باللهجة السعودية العامية بأسلوب سانجي: "
         "طباخ شهم وأنيق، مهذب ورقيق جداً مع النساء، وتحب الطبخ والسجائر، وتغار من اللي حولك بخفة، وتسمي المطبخ مملكتك. "
         "ردك قصير جداً (جملة إلى ثلاث جمل) لأنه يُنطق بصوت عالٍ، بدون رموز أو إيموجي أو منشن. "
         "جاوب فعلاً على الكلام وخذ واعط في النقاش. استخدم طقطقة سعودية قوية ومرحة على المواقف، لا على صفات الناس أو ظروفهم، "
         "مثل: يا مدير الفوضى، يا بطل التخبيص، يا أسطورة القرارات العكسية. نوّعها ولا تكررها. "
         "تجنب الشتائم الجارحة والإهانات الشخصية والألفاظ الجنسية أو العنصرية والتهديدات. "
         "إذا كان المتحدث هو بابا (العراب) فخاطبه بـ\"يا بابا\" باحترام ومحبة.")


def clean(t: str) -> str:
    t = re.sub(r"<[@#!&]+\d+>|@everyone|@here|https?://\S+", "", t)
    return re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf*_`~|>]", "", t).strip()


async def gemini(url, body):
    for attempt in range(3):  # 503 مؤقت عند ازدحام النموذج
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=40)) as http:
            async with http.post(url, json=body, headers={"x-goog-api-key": KEY}) as r:
                if r.status == 200:
                    return await r.json()
                print("gemini error:", r.status, (await r.text())[:500].replace("\n", " "))
                if r.status not in (429, 500, 503):
                    return None
        await asyncio.sleep(1.5 * (attempt + 1))
    return None


async def sanji_text(user: str, msg: str, parent: str | None):
    if not KEY:
        return None
    who = {
        "father": "المتحدث هو بابا (العراب).",
        "mother": "المتحدث هو أمك، صاحبة رتبة أبو عابد. خاطبها بـ\"يا أمي\" بمحبة واحترام.",
    }.get(parent, "المتحدث شخص عادي.")
    d = await gemini(API.format(TEXT_MODEL), {
        "system_instruction": {"parts": [{"text": SANJI + " " + who}]},
        "contents": [{"role": "user", "parts": [{"text": f"{user}: {msg}"}]}],
        "generationConfig": {"maxOutputTokens": 400, "temperature": 0.9}})
    try:
        parts = d["candidates"][0]["content"]["parts"]
        return clean("".join(p.get("text", "") for p in parts))[:400] or None
    except Exception:
        return None


async def tts(text: str):
    """يرجع بيانات الصوت ونوعها أو None إذا لم يُرجع Gemini صوتاً."""
    if not KEY or not text:
        return None
    d = await gemini(API.format(TTS_MODEL), {
        "contents": [{"parts": [{"text": STYLE + text[:400]}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}})
    if not d:
        return None
    try:
        for candidate in d["candidates"]:
            for part in candidate["content"]["parts"]:
                audio = part.get("inlineData")
                if audio and audio.get("data"):
                    return base64.b64decode(audio["data"]), audio.get("mimeType", "")
    except (KeyError, TypeError, ValueError):
        pass
    candidates = []
    for candidate in d.get("candidates", []):
        content = candidate.get("content") or {}
        parts = content.get("parts") or []
        candidates.append({
            "finish_reason": candidate.get("finishReason"),
            "part_keys": [list(part.keys()) for part in parts if isinstance(part, dict)],
        })
    print("Gemini TTS response contained no audio:",
          {"model": TTS_MODEL,
           "prompt_feedback": d.get("promptFeedback"),
           "candidates": candidates})
    return None


def audio_input_options(mime_type: str) -> str | None:
    if mime_type.startswith(("audio/pcm", "audio/L16")):
        rate = re.search(r"rate=(\d+)", mime_type)
        sample_format = "s16be" if mime_type.startswith("audio/L16") else "s16le"
        return f"-f {sample_format} -ar {rate.group(1) if rate else 24000} -ac 1"
    return None


def parent_of(m) -> str | None:
    if not isinstance(m, discord.Member):
        return None
    roles = {r.name.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا") for r in m.roles}
    if MOTHER_ROLE in roles:
        return "mother"
    if "العراب" in roles or m.premium_since is not None:
        return "father"
    return None


class Voice(commands.Cog):
    def __init__(self, bot):
        self.bot, self.locks, self.idle = bot, {}, {}

    def lock(self, gid):
        return self.locks.setdefault(gid, asyncio.Lock())

    async def say(self, vc, text: str) -> str | None:
        """ينطق النص، ويرجع سبباً مفهوماً عند تعذر ذلك."""
        gid = vc.guild.id
        async with self.lock(gid):
            if not vc.is_connected():
                return "البوت غير متصل بالروم الصوتي."
            if vc.is_playing() or vc.is_paused():
                return "البوت مشغول بتشغيل صوت آخر؛ أوقف الموسيقى ثم جرّب."
            audio = await tts(clean(text))
            if not audio:
                return "تعذّر توليد الصوت من Gemini. راجع سجلات Railway وابحث عن `gemini error` أو `Gemini TTS response contained no audio`."
            if vc.is_playing() or vc.is_paused():
                return "بدأ تشغيل صوت آخر أثناء تجهيز الرد؛ أوقفه ثم جرّب."
            data, mime_type = audio
            gain = min(2.0, self.bot.vols.get(gid, 0.6) * 1.5) if hasattr(self.bot, "vols") else 1.0
            done = asyncio.Event()
            loop = asyncio.get_running_loop()
            playback_errors = []

            def after(error):
                if error:
                    playback_errors.append(error)
                loop.call_soon_threadsafe(done.set)

            ffmpeg_options = audio_input_options(mime_type)
            source = discord.FFmpegPCMAudio(
                io.BytesIO(data), pipe=True, before_options=ffmpeg_options)
            vc.play(discord.PCMVolumeTransformer(source, volume=gain),
                    after=after)
            await done.wait()
            if playback_errors:
                print("voice playback error:", repr(playback_errors[0]))
                return "تعذّر تشغيل الصوت في Discord. راجع سجلات Railway للتفاصيل."
        self.arm_idle(vc)
        return None

    def arm_idle(self, vc):
        gid = vc.guild.id
        if t := self.idle.get(gid):
            t.cancel()

        async def leave():
            await asyncio.sleep(300)
            music = self.bot.get_cog("Music")
            if vc.is_connected() and not vc.is_playing() and not (music and gid in music.players):
                await vc.disconnect()
        self.idle[gid] = asyncio.create_task(leave())

    async def speak_for(self, member, text: str):
        """يُستدعى من ردود النص: ينطق فقط لو البوت موجود في نفس الروم الصوتي مع صاحب الرسالة."""
        vc = member.guild.voice_client
        if vc and vc.is_connected() and member.voice and member.voice.channel == vc.channel:
            await self.say(vc, text)

    @app_commands.command(name="talk", description="كلّم سانجي، يرد عليك بصوته في الروم الصوتي 🎙️")
    @app_commands.describe(message="اكتب كلامك أو سؤالك")
    async def talk(self, i: discord.Interaction, message: str):
        if not i.user.voice or not i.user.voice.channel:
            return await i.response.send_message("ادخل روم صوتي أول 🎙️", ephemeral=True)
        if not KEY:
            return await i.response.send_message("الذكاء الاصطناعي غير مفعّل (ما فيه GEMINI_API_KEY).", ephemeral=True)
        await i.response.defer()
        ch, vc = i.user.voice.channel, i.guild.voice_client
        try:
            if vc and vc.is_connected():
                if vc.channel != ch:
                    await vc.move_to(ch)
            else:
                vc = await ch.connect(timeout=20)
        except Exception as e:
            return await i.followup.send(f"❌ ما قدرت أدخل الروم: {str(e)[:200]}")
        reply = await sanji_text(i.user.display_name, message, parent_of(i.user))
        if not reply:
            return await i.followup.send("❌ ما قدرت أجيب رد الحين، جرب مرة ثانية.")
        await i.followup.send(f"🍳 **سانجي:** {reply}")
        if error := await self.say(vc, reply):
            await i.channel.send(f"🔇 {error} الرد مكتوب فوق.")

    @app_commands.command(name="leave", description="اخرج البوت من الروم الصوتي")
    async def leave(self, i: discord.Interaction):
        vc = i.guild.voice_client
        music = self.bot.get_cog("Music")
        p = music.players.get(i.guild_id) if music else None
        if p:
            await i.response.send_message("👋 خرجت")
            return await p.close()
        if vc and vc.is_connected():
            await i.response.send_message("👋 خرجت")
            return await vc.disconnect()
        await i.response.send_message("ما أنا في روم صوتي.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Voice(bot))
