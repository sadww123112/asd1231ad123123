import discord
from discord import app_commands
from discord.ext import commands
import random

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# اللغة الافتراضية لكل سيرفر (مؤقتة فقط)
server_languages = {}

messages = {
    'no_permission': {'en': 'You do not have permission.', 'ar': 'ليس لديك صلاحية.'},
    'kick_success': {'en': 'User {member} has been kicked!', 'ar': 'تم طرد العضو {member}!'},
    'ban_success': {'en': 'User {member} has been banned!', 'ar': 'تم حظر العضو {member}!'},
    'unban_success': {'en': 'User {member} has been unbanned!', 'ar': 'تم رفع الحظر عن العضو {member}!'},
    'mute_success': {'en': 'User {member} has been muted.', 'ar': 'تم كتم العضو {member}.'},
    'unmute_success': {'en': 'User {member} has been unmuted.', 'ar': 'تم فك كتم العضو {member}.'},
    'clear_success': {'en': '{count} messages have been deleted.', 'ar': 'تم حذف {count} رسالة.'},
    'invis_success': {'en': 'Channel hidden from everyone!', 'ar': 'تم إخفاء القناة عن الجميع!'},
    'vis_success': {'en': 'Channel visible to everyone!', 'ar': 'تم إظهار القناة للجميع!'},
    'lock_success': {'en': 'Channel locked!', 'ar': 'تم قفل القناة!'},
    'unlock_success': {'en': 'Channel unlocked!', 'ar': 'تم فتح القناة!'},
    'slowmode_success': {'en': 'Slowmode set to {seconds} seconds!', 'ar': 'تم ضبط السلو مود {seconds} ثانية!'},
    'role_added': {'en': 'Role {role} added to {member}!', 'ar': 'تم إضافة الرتبة {role} للعضو {member}!'},
    'role_removed': {'en': 'Role {role} removed from {member}!', 'ar': 'تم إزالة الرتبة {role} من العضو {member}!'}
}

def get_lang(guild_id):
    return server_languages.get(guild_id, 'ar')

def is_admin(interaction: discord.Interaction):
    return interaction.user.guild_permissions.administrator

# ---------- جاهزية البوت ----------
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'Logged in as {bot.user}')

# ---------- أوامر الأعضاء ----------
@bot.tree.command(name="kick", description="Kick a member (Administrator only)")
@app_commands.describe(member="Member to kick", reason="Reason")
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    await member.kick(reason=reason)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['kick_success'][lang].format(member=member))

@bot.tree.command(name="ban", description="Ban a member (Administrator only)")
@app_commands.describe(member="Member to ban", reason="Reason")
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    await member.ban(reason=reason)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['ban_success'][lang].format(member=member))

@bot.tree.command(name="unban", description="Unban a member by ID (Administrator only)")
@app_commands.describe(user_id="ID of user to unban")
async def unban(interaction: discord.Interaction, user_id: str):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    user = await bot.fetch_user(int(user_id))
    await interaction.guild.unban(user)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['unban_success'][lang].format(member=user))

@bot.tree.command(name="mute", description="Mute a member (Administrator only)")
@app_commands.describe(member="Member to mute")
async def mute(interaction: discord.Interaction, member: discord.Member):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    mute_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if not mute_role:
        mute_role = await interaction.guild.create_role(name="Muted")
        for channel in interaction.guild.channels:
            await channel.set_permissions(mute_role, speak=False, send_messages=False)
    await member.add_roles(mute_role)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['mute_success'][lang].format(member=member))

@bot.tree.command(name="unmute", description="Unmute a member (Administrator only)")
@app_commands.describe(member="Member to unmute")
async def unmute(interaction: discord.Interaction, member: discord.Member):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    mute_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if mute_role:
        await member.remove_roles(mute_role)
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['unmute_success'][lang].format(member=member))
    else:
        await interaction.response.send_message("Mute role not found.", ephemeral=True)

@bot.tree.command(name="clear", description="Clear messages (Administrator only)")
@app_commands.describe(number="Number of messages to delete")
async def clear(interaction: discord.Interaction, number: int):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    deleted = await interaction.channel.purge(limit=number)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['clear_success'][lang].format(count=len(deleted)), ephemeral=True)

# ---------- إدارة القنوات ----------
@bot.tree.command(name="invis", description="Hide this channel from everyone (Administrator only)")
async def invis(interaction: discord.Interaction):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.view_channel = False
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['invis_success'][lang])

@bot.tree.command(name="vis", description="Make this channel visible to everyone (Administrator only)")
async def vis(interaction: discord.Interaction):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.view_channel = True
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['vis_success'][lang])

@bot.tree.command(name="lock", description="Lock this channel (Administrator only)")
async def lock(interaction: discord.Interaction):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.send_messages = False
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['lock_success'][lang])

@bot.tree.command(name="unlock", description="Unlock this channel (Administrator only)")
async def unlock(interaction: discord.Interaction):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.send_messages = True
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['unlock_success'][lang])

@bot.tree.command(name="slowmode", description="Set slowmode in this channel (Administrator only)")
@app_commands.describe(seconds="Seconds per message")
async def slowmode(interaction: discord.Interaction, seconds: int):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    await interaction.channel.edit(slowmode_delay=seconds)
    lang = get_lang(interaction.guild.id)
    await interaction.response.send_message(messages['slowmode_success'][lang].format(seconds=seconds))

# ---------- إدارة الرتب ----------
@bot.tree.command(name="addrole", description="Add a role to a member (Administrator only)")
@app_commands.describe(member="Member", role="Role name")
async def addrole(interaction: discord.Interaction, member: discord.Member, role: str):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    role_obj = discord.utils.get(interaction.guild.roles, name=role)
    if role_obj:
        await member.add_roles(role_obj)
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['role_added'][lang].format(role=role, member=member))
    else:
        await interaction.response.send_message("Role not found.", ephemeral=True)

@bot.tree.command(name="removerole", description="Remove a role from a member (Administrator only)")
@app_commands.describe(member="Member", role="Role name")
async def removerole(interaction: discord.Interaction, member: discord.Member, role: str):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    role_obj = discord.utils.get(interaction.guild.roles, name=role)
    if role_obj:
        await member.remove_roles(role_obj)
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['role_removed'][lang].format(role=role, member=member))
    else:
        await interaction.response.send_message("Role not found.", ephemeral=True)

# ---------- أمر إرسال DM (Administrator only) ----------
@bot.tree.command(name="dm", description="Send a direct message to a member (Admin only)")
@app_commands.describe(member="Member to DM", message="Message content")
async def dm(interaction: discord.Interaction, member: discord.Member, message: str):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    try:
        await member.send(message)
        await interaction.response.send_message(f"Message sent to {member.mention}!", ephemeral=True)
    except:
        await interaction.response.send_message("Failed to send DM.", ephemeral=True)

# ---------- أمر إنشاء Embed (Administrator only) ----------
@bot.tree.command(name="create_embed", description="Create an embed message (Admin only)")
@app_commands.describe(title="Embed Title", description="Embed Description")
async def create_embed(interaction: discord.Interaction, title: str, description: str):
    if not is_admin(interaction):
        lang = get_lang(interaction.guild.id)
        await interaction.response.send_message(messages['no_permission'][lang], ephemeral=True)
        return
    embed = discord.Embed(title=title, description=description, color=discord.Color.green())
    await interaction.response.send_message(embed=embed)

# ---------- تغيير اللغة ----------
@bot.tree.command(name="setlang", description="Set bot language")
@app_commands.describe(language="ar or en")
async def setlang(interaction: discord.Interaction, language: str):
    if language.lower() not in ['ar', 'en']:
        await interaction.response.send_message("Invalid language.", ephemeral=True)
        return
    server_languages[interaction.guild.id] = language.lower()
    await interaction.response.send_message(f"Language set to {language.lower()}!", ephemeral=True)

# ---------- الألعاب الأربعة ----------
@bot.tree.command(name="coinflip", description="Flip a coin")
async def coinflip(interaction: discord.Interaction):
    result = random.choice(["Heads", "Tails"])
    lang = get_lang(interaction.guild.id)
    text = result if lang=='en' else ("وجه" if result=="Heads" else "كتابة")
    await interaction.response.send_message(f"🎲 {text}")

@bot.tree.command(name="rps", description="Rock-Paper-Scissors")
@app_commands.describe(choice="rock, paper, or scissors")
async def rps(interaction: discord.Interaction, choice: str):
    options = ["rock", "paper", "scissors"]
    choice = choice.lower()
    if choice not in options:
        await interaction.response.send_message("Invalid choice!", ephemeral=True)
        return
    bot_choice = random.choice(options)
    winner = "Draw"
    if (choice=="rock" and bot_choice=="scissors") or (choice=="paper" and bot_choice=="rock") or (choice=="scissors" and bot_choice=="paper"):
        winner = "You won!"
    elif choice == bot_choice:
        winner = "Draw"
    else:
        winner = "Bot won!"
    lang = get_lang(interaction.guild.id)
    if lang=='ar':
        winner = {"You won!":"لقد فزت!","Bot won!":"فاز البوت!","Draw":"تعادل"}[winner]
    await interaction.response.send_message(f"Your choice: {choice}\nBot choice: {bot_choice}\nResult: {winner}")

@bot.tree.command(name="dice", description="Roll a dice")
async def dice(interaction: discord.Interaction):
    result = random.randint(1,6)
    await interaction.response.send_message(f"🎲 Dice result: {result}")

@bot.tree.command(name="guessnumber", description="Guess a number between 1 and 10")
@app_commands.describe(number="Your guess")
async def guessnumber(interaction: discord.Interaction, number: int):
    if number<1 or number>10:
        await interaction.response.send_message("Number must be between 1 and 10!", ephemeral=True)
        return
    bot_number = random.randint(1,10)
    if number == bot_number:
        await interaction.response.send_message(f"You guessed {number}, I chose {bot_number}. 🎉 You won!")
    else:
        await interaction.response.send_message(f"You guessed {number}, I chose {bot_number}. 😢 You lost!")

# ---------- أمر Help ----------
@bot.tree.command(name="help", description="Show all bot commands")
async def help_command(interaction: discord.Interaction):
    lang = get_lang(interaction.guild.id)
    
    embed = discord.Embed(title="Bot Commands" if lang=='en' else "أوامر البوت", color=discord.Color.blue())
    
    if lang=='en':
        embed.add_field(name="/kick", value="Kick a member (Administrator only)", inline=False)
        embed.add_field(name="/ban", value="Ban a member (Administrator only)", inline=False)
        embed.add_field(name="/unban", value="Unban a member by ID (Administrator only)", inline=False)
        embed.add_field(name="/mute", value="Mute a member (Administrator only)", inline=False)
        embed.add_field(name="/unmute", value="Unmute a member (Administrator only)", inline=False)
        embed.add_field(name="/clear", value="Clear messages in the channel (Administrator only)", inline=False)
        embed.add_field(name="/invis", value="Hide this channel from everyone (Administrator only)", inline=False)
        embed.add_field(name="/vis", value="Make this channel visible to everyone (Administrator only)", inline=False)
        embed.add_field(name="/lock", value="Lock this channel (Administrator only)", inline=False)
        embed.add_field(name="/unlock", value="Unlock this channel (Administrator only)", inline=False)
        embed.add_field(name="/slowmode", value="Set slowmode in this channel (Administrator only)", inline=False)
        embed.add_field(name="/addrole", value="Add a role to a member (Administrator only)", inline=False)
        embed.add_field(name="/removerole", value="Remove a role from a member (Administrator only)", inline=False)
        embed.add_field(name="/create_embed", value="Create an embed message (Administrator only)", inline=False)
        embed.add_field(name="/dm", value="Send a direct message to a member (Administrator only)", inline=False)
        embed.add_field(name="/setlang", value="Set bot language (ar/en)", inline=False)
        embed.add_field(name="/coinflip", value="Flip a coin", inline=False)
        embed.add_field(name="/rps", value="Play Rock-Paper-Scissors", inline=False)
        embed.add_field(name="/dice", value="Roll a dice", inline=False)
        embed.add_field(name="/guessnumber", value="Guess a number between 1-10", inline=False)
    else:
        embed.add_field(name="/kick", value="طرد عضو من السيرفر (للمشرفين فقط)", inline=False)
        embed.add_field(name="/ban", value="حظر عضو من السيرفر (للمشرفين فقط)", inline=False)
        embed.add_field(name="/unban", value="رفع الحظر عن عضو بالـ ID (للمشرفين فقط)", inline=False)
        embed.add_field(name="/mute", value="كتم عضو (للمشرفين فقط)", inline=False)
        embed.add_field(name="/unmute", value="فك كتم عضو (للمشرفين فقط)", inline=False)
        embed.add_field(name="/clear", value="مسح رسائل القناة (للمشرفين فقط)", inline=False)
        embed.add_field(name="/invis", value="إخفاء القناة عن الجميع (للمشرفين فقط)", inline=False)
        embed.add_field(name="/vis", value="إظهار القناة للجميع (للمشرفين فقط)", inline=False)
        embed.add_field(name="/lock", value="قفل القناة (للمشرفين فقط)", inline=False)
        embed.add_field(name="/unlock", value="فتح القناة (للمشرفين فقط)", inline=False)
        embed.add_field(name="/slowmode", value="تفعيل وضع السلو مود بالقناة (للمشرفين فقط)", inline=False)
        embed.add_field(name="/addrole", value="إعطاء رتبة لعضو (للمشرفين فقط)", inline=False)
        embed.add_field(name="/removerole", value="إزالة رتبة من عضو (للمشرفين فقط)", inline=False)
        embed.add_field(name="/create_embed", value="إنشاء رسالة Embed (للمشرفين فقط)", inline=False)
        embed.add_field(name="/dm", value="إرسال رسالة خاصة لعضو (للمشرفين فقط)", inline=False)
        embed.add_field(name="/setlang", value="تغيير لغة البوت (ar/en)", inline=False)
        embed.add_field(name="/coinflip", value="اقلب عملة", inline=False)
        embed.add_field(name="/rps", value="لعب حجر ورقة مقص", inline=False)
        embed.add_field(name="/dice", value="رمي الزهر", inline=False)
        embed.add_field(name="/guessnumber", value="خمن رقم بين 1 و 10", inline=False)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ---------- تشغيل البوت ----------
bot.run("MTQxNDMyMjIyMTk3NDk1MDA1MA.GzoB_J.9V4Y1wp4LpaFRN-tY7Fw-j6xaiXN3NMHqDQZrM")
