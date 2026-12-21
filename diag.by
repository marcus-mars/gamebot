"""
اختبار الصوت:  /voicetest
يدخل رومك، يعرض إصدارات المكتبات، ويشغّل نغمة 4 ثواني (بدون يوتيوب ولا ساوندكلاود).
"""

import asyncio
import shutil
import importlib.metadata as md

import discord
from discord import app_commands
from discord.ext import commands


def ver(name: str) -> str:
    try:
        return md.version(name)
    except md.PackageNotFoundError:
        return "❌ غير مثبتة"


class Diag(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="voicetest", description="اختبار صوت البوت: نغمة 4 ثواني + فحص الإصدارات")
    async def voicetest(self, i: discord.Interaction):
        if not i.user.voice or not i.user.voice.channel:
            return await i.response.send_message("ادخل روم صوتي أول 🎙️", ephemeral=True)
        await i.response.defer(ephemeral=True)
        info = (f"discord.py: **{ver('discord.py')}**\ndavey: **{ver('davey')}**\n"
                f"PyNaCl: **{ver('PyNaCl')}**\nyt-dlp: **{ver('yt-dlp')}**\n"
                f"ffmpeg: **{shutil.which('ffmpeg') or '❌ غير موجود'}**")
        vc = i.guild.voice_client
        if vc and vc.is_playing():
            return await i.followup.send(info + "\n\nالبوت يشغّل شي الحين، أوقفه وجرّب.", ephemeral=True)
        created = vc is None
        try:
            if created:
                vc = await i.user.voice.channel.connect(timeout=20)
            src = discord.PCMVolumeTransformer(
                discord.FFmpegPCMAudio("sine=frequency=440:duration=4", before_options="-f lavfi", options="-vn"),
                volume=0.5)
        except Exception as e:
            return await i.followup.send(f"{info}\n\n❌ فشل التجهيز: {str(e)[:300]}", ephemeral=True)
        done = asyncio.Event()
        vc.play(src, after=lambda err: self.bot.loop.call_soon_threadsafe(done.set))
        await i.followup.send(f"{info}\n\n🔊 أشغّل نغمة 4 ثواني الحين... سمعتها؟", ephemeral=True)
        try:
            await asyncio.wait_for(done.wait(), 15)
        except asyncio.TimeoutError:
            pass
        if created:
            await vc.disconnect()


async def setup(bot):
    await bot.add_cog(Diag(bot))
