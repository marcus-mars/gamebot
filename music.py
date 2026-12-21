"""
موسيقى يوتيوب في الروم الصوتي:  /music اسم الأغنية أو رابط
يحتاج: ffmpeg + yt-dlp + PyNaCl + davey (انظر requirements.txt)
اختياري: متغير YT_COOKIES (محتوى ملف cookies.txt) لو يوتيوب طلب تسجيل دخول.
"""

import asyncio
import os
import re
from collections import deque
from dataclasses import dataclass, field

import discord
from discord import app_commands
from discord.ext import commands
import yt_dlp

COOKIES = None
_raw = (os.getenv("YT_COOKIES") or "").strip()
if _raw and ("\t" in _raw) and ("youtube" in _raw or "google" in _raw):  # صيغة Netscape فقط، وإلا نتجاهلها
    COOKIES = "/tmp/yt_cookies.txt"
    with open(COOKIES, "w", encoding="utf-8") as f:
        f.write(_raw + "\n")
elif _raw:
    print("YT_COOKIES ignored: not a valid cookies.txt")

YT_RE = re.compile(r"https?://(www\.|m\.|music\.)?(youtube\.com|youtu\.be)/", re.I)

DEFAULT_VOL, MAX_VOL = 0.6, 2.0  # الصوت الافتراضي 60% والحد الأعلى 200%

FF = {"before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5", "options": "-vn"}


def ydl(**o):
    o = {"quiet": True, "no_warnings": True, "noplaylist": True, **o}
    if COOKIES and o.pop("yt", False):  # الكوكيز ليوتيوب فقط
        o["cookiefile"] = COOKIES
    o.pop("yt", None)
    try:  # yt-dlp الحديث يحتاج بيئة JavaScript (node/deno) ليوتيوب
        return yt_dlp.YoutubeDL({**o, "js_runtimes": {"deno": {}, "node": {}}})
    except Exception:
        return yt_dlp.YoutubeDL(o)


def fmt(s) -> str:
    s = int(s or 0)
    if not s:
        return "؟"
    return f"{s // 3600}:{s % 3600 // 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


@dataclass
class Track:
    title: str
    url: str
    dur: int
    chan: str
    alts: list = field(default_factory=list, repr=False)  # بدائل لو تعذّر تشغيل هذا المقطع (مثلاً DRM)


def yt_title(url: str) -> str:
    """عنوان فيديو يوتيوب بدون تسجيل دخول (oEmbed)، للبحث عنه في ساوند كلاود."""
    import json, urllib.parse, urllib.request
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe="")
    with urllib.request.urlopen(u, timeout=10) as r:
        return json.load(r).get("title", "")


def search(q: str) -> list:
    for prefix, yt in (("scsearch5", False), ("ytsearch5", True)):  # ساوند كلاود أولاً (يوتيوب يحظر سيرفرات Railway)
        try:
            with ydl(extract_flat=True, yt=yt) as y:
                info = y.extract_info(f"{prefix}:{q}", download=False)
        except Exception as e:
            print("search failed:", prefix, str(e)[:150])
            continue
        out = [Track(e.get("title", "؟"), e.get("url") or f"https://www.youtube.com/watch?v={e['id']}",
                     e.get("duration") or 0, e.get("channel") or e.get("uploader") or "")
               for e in info.get("entries", []) if e and (e.get("url") or e.get("id"))]
        if out:
            for t in out:
                t.alts = [x for x in out if x is not t]
            return out
    return []


def find(q: str) -> list:
    if re.match(r"https?://", q):
        try:
            with ydl(yt=bool(YT_RE.match(q))) as y:
                e = y.extract_info(q, download=False)
            return [Track(e.get("title", "؟"), e.get("webpage_url") or q, e.get("duration") or 0, e.get("uploader") or "")]
        except Exception as err:
            if not YT_RE.match(q):
                raise
            print("youtube link failed:", str(err)[:150])
            try:  # يوتيوب يرفض السيرفر: نجيب العنوان ونبحث عنه في ساوند كلاود
                title = yt_title(q)
            except Exception:
                title = ""
            if not title:
                raise
            return search(title)
    return search(q)


def stream(url: str) -> str:
    with ydl(format="bestaudio/best", yt=bool(YT_RE.match(url))) as y:
        return y.extract_info(url, download=False)["url"]


class Controls(discord.ui.View):
    def __init__(self, p):
        super().__init__(timeout=None)
        self.p = p

    def ok(self, i) -> bool:
        v = self.p.vc
        return bool(v and i.user.voice and i.user.voice.channel == v.channel)

    @discord.ui.button(label="إيقاف/متابعة", emoji="⏯️", style=discord.ButtonStyle.secondary)
    async def pause(self, i, b):
        if not self.ok(i):
            return await i.response.send_message("لازم تكون في نفس الروم الصوتي 🎙️", ephemeral=True)
        v = self.p.vc
        if v.is_paused():
            v.resume(); msg = "▶️ تمت المتابعة"
        elif v.is_playing():
            v.pause(); msg = "⏸️ إيقاف مؤقت"
        else:
            msg = "ما فيه شي يشتغل"
        await i.response.send_message(msg, ephemeral=True)

    def _vol(self, d):
        return self.p.cog.set_volume(self.p.guild.id, self.p.vol + d)

    @discord.ui.button(label="خفض", emoji="🔉", style=discord.ButtonStyle.secondary)
    async def vol_down(self, i, b):
        if not self.ok(i):
            return await i.response.send_message("لازم تكون في نفس الروم الصوتي 🎙️", ephemeral=True)
        await i.response.send_message(f"🔉 الصوت {round(self._vol(-0.1) * 100)}%", ephemeral=True)

    @discord.ui.button(label="رفع", emoji="🔊", style=discord.ButtonStyle.secondary)
    async def vol_up(self, i, b):
        if not self.ok(i):
            return await i.response.send_message("لازم تكون في نفس الروم الصوتي 🎙️", ephemeral=True)
        await i.response.send_message(f"🔊 الصوت {round(self._vol(0.1) * 100)}%", ephemeral=True)

    @discord.ui.button(label="تخطي", emoji="⏭️", style=discord.ButtonStyle.primary)
    async def skip(self, i, b):
        if not self.ok(i):
            return await i.response.send_message("لازم تكون في نفس الروم الصوتي 🎙️", ephemeral=True)
        await i.response.send_message(f"⏭️ {i.user.display_name} تخطّى المقطع")
        self.p.vc.stop()

    @discord.ui.button(label="إيقاف", emoji="⏹️", style=discord.ButtonStyle.danger)
    async def stop_(self, i, b):
        if not self.ok(i):
            return await i.response.send_message("لازم تكون في نفس الروم الصوتي 🎙️", ephemeral=True)
        await i.response.send_message("⏹️ تم إيقاف الموسيقى والخروج من الروم")
        await self.p.close()


class Pick(discord.ui.View):
    """قائمة اختيار: اختر الأغنية المطلوبة من النتائج (يمكن اختيار أكثر من واحدة لإضافتها للقائمة)."""

    def __init__(self, cog, results):
        super().__init__(timeout=120)
        self.cog, self.res, self.msg = cog, results, None
        sel = discord.ui.Select(placeholder="🎵 اختر الأغنية", options=[
            discord.SelectOption(label=t.title[:100] or "؟", value=str(k), description=f"{fmt(t.dur)} • {t.chan}"[:100])
            for k, t in enumerate(results)])
        sel.callback = self.cb(sel)
        self.add_item(sel)

    def cb(self, sel):
        async def f(i):
            if not i.user.voice or not i.user.voice.channel:
                return await i.response.send_message("ادخل روم صوتي أول 🎙️", ephemeral=True)
            await i.response.defer()
            p, err = await self.cog.player_for(i)
            if err:
                return await i.followup.send(err, ephemeral=True)
            t = self.res[int(sel.values[0])]
            await i.followup.send(f"➕ {i.user.display_name} اختار: **{t.title}**")
            await p.add(t)
        return f

    async def on_timeout(self):
        if self.msg:
            try:
                await self.msg.edit(view=None)
            except discord.HTTPException:
                pass


class Player:
    def __init__(self, cog, guild, channel, vc):
        self.cog, self.guild, self.channel, self.vc = cog, guild, channel, vc
        self.q, self.cur, self.msg, self.idle, self.closed = deque(), None, None, None, False
        self.vol = cog.vols.get(guild.id, DEFAULT_VOL)

    async def add(self, t: Track):
        self.q.append(t)
        if self.cur is None:
            await self.next()

    def after(self, err):
        if err:
            print("player error:", err)
        if not self.closed:
            asyncio.run_coroutine_threadsafe(self.next(), self.cog.bot.loop)

    async def next(self):
        if self.closed:
            return
        if self.idle:
            self.idle.cancel(); self.idle = None
        if self.msg:
            try:
                await self.msg.edit(view=None)
            except discord.HTTPException:
                pass
            self.msg = None
        if not self.q:
            self.cur = None
            self.idle = asyncio.create_task(self.leave_later())
            return
        self.cur = self.q.popleft()
        loop, last = asyncio.get_running_loop(), None
        for cand in [self.cur] + self.cur.alts[:3]:
            try:
                url = await loop.run_in_executor(None, stream, cand.url)
                self.vc.play(discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(url, **FF), volume=self.vol), after=self.after)
                if cand is not self.cur:
                    await self.channel.send(f"⚠️ **{self.cur.title}** ما يشتغل (محمي)، شغّلت بدله: **{cand.title}**")
                    self.cur = cand
                break
            except FileNotFoundError:
                self.cur = None
                return await self.channel.send("❌ ffmpeg غير مثبت على الاستضافة (أضف RAILWAY_DEPLOY_APT_PACKAGES).")
            except Exception as e:
                last = e
        else:
            await self.channel.send(f"❌ ما قدرت أشغّل **{self.cur.title}**: {str(last)[:300]}")
            self.cur = None
            return await self.next()
        e = discord.Embed(title="🎵 يشتغل الحين", color=0xE74C3C,
                          description=f"**[{self.cur.title}]({self.cur.url})**\n⏱️ {fmt(self.cur.dur)} • {self.cur.chan}")
        if self.q:
            e.set_footer(text=f"في القائمة: {len(self.q)}")
        self.msg = await self.channel.send(embed=e, view=Controls(self))

    async def leave_later(self):
        await asyncio.sleep(120)
        if self.cur is None and not self.q and not self.closed:
            await self.channel.send("👋 خرجت من الروم الصوتي لعدم النشاط.")
            await self.close()

    async def close(self):
        self.closed = True
        if self.idle and self.idle is not asyncio.current_task():
            self.idle.cancel()
        self.q.clear()
        if self.vc and self.vc.is_connected():
            try:
                await self.vc.disconnect()
            except Exception:
                pass
        self.cog.players.pop(self.guild.id, None)


class Music(commands.Cog):
    def __init__(self, bot):
        self.bot, self.players, self.vols = bot, {}, {}
        bot.vols = self.vols  # صوت كل سيرفر، يشاركه كوج الكلام

    def set_volume(self, gid: int, v: float) -> float:
        v = max(0.0, min(MAX_VOL, round(v, 2)))
        self.vols[gid] = v
        p = self.players.get(gid)
        if p:
            p.vol = v
            src = p.vc.source if p.vc else None
            if isinstance(src, discord.PCMVolumeTransformer):
                src.volume = v
        return v

    @app_commands.command(name="volume", description="غيّر مستوى صوت البوت (0 إلى 200)")
    @app_commands.describe(level="النسبة المئوية، 100 = صوت عالي، 60 = الافتراضي")
    async def volume(self, i: discord.Interaction, level: app_commands.Range[int, 0, 200]):
        v = self.set_volume(i.guild_id, level / 100)
        await i.response.send_message(f"🔊 تم ضبط الصوت على **{round(v * 100)}%**")

    async def player_for(self, i):
        """يرجع (المشغّل، رسالة خطأ). يدخل الروم الصوتي لو ما كان فيه."""
        p, ch = self.players.get(i.guild_id), i.user.voice.channel
        if p and p.vc and p.vc.is_connected():
            if p.vc.channel != ch:
                return None, f"البوت شغّال في {p.vc.channel.mention}، ادخل نفس الروم."
        else:
            try:
                vc = i.guild.voice_client
                if vc and vc.is_connected():
                    if vc.channel != ch:
                        await vc.move_to(ch)
                else:
                    vc = await ch.connect(timeout=20)
            except Exception as e:
                return None, f"❌ ما قدرت أدخل الروم: {str(e)[:300]}"
            p = self.players[i.guild_id] = Player(self, i.guild, i.channel, vc)
        p.channel = i.channel
        return p, None

    @app_commands.command(name="music", description="ابحث عن أغنية واختر من النتائج لتشغيلها في الروم الصوتي 🎵")
    @app_commands.describe(query="اسم الأغنية أو رابط")
    async def music(self, i: discord.Interaction, query: str):
        if not i.user.voice or not i.user.voice.channel:
            return await i.response.send_message("ادخل روم صوتي أول 🎙️", ephemeral=True)
        await i.response.defer()
        try:
            results = await asyncio.get_running_loop().run_in_executor(None, find, query)
        except Exception as e:
            return await i.followup.send(f"❌ فشل البحث: {str(e)[:300]}")
        if not results:
            return await i.followup.send("ما لقيت شي بهذا الاسم 🤷")
        if len(results) == 1:  # رابط مباشر: يشتغل على طول
            p, err = await self.player_for(i)
            if err:
                return await i.followup.send(err)
            await i.followup.send(f"🎵 **{results[0].title}**")
            return await p.add(results[0])
        rows = "\n".join(f"**{k + 1}.** {t.title} — {fmt(t.dur)} • {t.chan}" for k, t in enumerate(results))
        view = Pick(self, results)
        view.msg = await i.followup.send(embed=discord.Embed(title=f"🔎 نتائج البحث: {query[:100]}", description=(
            rows + "\n\nاختر الأغنية من القائمة تحت."), color=0xE74C3C), view=view, wait=True)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.id == self.bot.user.id and after.channel is None:
            p = self.players.pop(member.guild.id, None)
            if p:
                p.closed = True
            return
        p = self.players.get(member.guild.id)
        if p and p.vc and p.vc.is_connected() and not [m for m in p.vc.channel.members if not m.bot]:
            await p.channel.send("👋 الروم فاضي، خرجت.")
            await p.close()


async def setup(bot):
    await bot.add_cog(Music(bot))
await bot.load_extension("diag")
