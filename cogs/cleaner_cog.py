import discord
from discord.ext import commands
import os
import io
import time
from utils.code_cleaner import clean_code

class CleanerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="sync")
    @commands.is_owner()
    async def sync_commands(self, ctx: commands.Context, scope: str = None):
        async with ctx.typing():
            try:
                if scope == "guild":
                    self.bot.tree.copy_global_to(guild=ctx.guild)
                    synced = await self.bot.tree.sync(guild=ctx.guild)
                    scope_desc = f"to this guild ({ctx.guild.name})"
                else:
                    synced = await self.bot.tree.sync()
                    scope_desc = "globally"
                embed = discord.Embed(
                    title="✅ Synchronization Successful",
                    description=f"Synced {len(synced)} command(s) {scope_desc}.",
                    color=discord.Color.from_str("#2ecc71")
                )
                await ctx.send(embed=embed)
            except Exception as e:
                embed = discord.Embed(
                    title="❌ Synchronization Failed",
                    description=f"Failed to sync commands: `{str(e)}`",
                    color=discord.Color.from_str("#e74c3c")
                )
                await ctx.send(embed=embed)

    @commands.command(name="clean")
    async def clean_prefix(self, ctx: commands.Context, *, args: str = None):
        async with ctx.typing():
            code_content, lang, remove_docstrings = self.parse_prefix_args(ctx.message.content, ctx.prefix)
            
            source_type = None
            data = None
            
            if ctx.message.attachments:
                source_type = "file"
                data = ctx.message.attachments[0]
                _, ext = os.path.splitext(data.filename)
                lang = ext.lstrip('.')
            elif code_content:
                source_type = "text"
                data = code_content

            async def send_reply(content=None, embed=None, file=None):
                await ctx.send(content=content, embed=embed, file=file)

            if not source_type:
                await self.send_no_code_embed(send_reply)
                return

            await self.process_and_send_clean_result(
                send_reply=send_reply,
                source_type=source_type,
                data=data,
                lang=lang,
                remove_docstrings=remove_docstrings,
                filename_default=f"code.{lang if lang else 'txt'}"
            )

    @discord.app_commands.command(
        name="clean",
        description="Removes comments from your code and returns clean code."
    )
    @discord.app_commands.describe(
        code="Paste your code here (optional if you upload a file)",
        file="Upload a code file to clean (optional)",
        remove_docstrings="Set to True to also remove Python docstrings (default: False)"
    )
    async def clean_slash(
        self,
        interaction: discord.Interaction,
        code: str = None,
        file: discord.Attachment = None,
        remove_docstrings: bool = False
    ):
        await interaction.response.defer()

        source_type = None
        data = None
        lang = ""

        if file:
            source_type = "file"
            data = file
            _, ext = os.path.splitext(file.filename)
            lang = ext.lstrip('.')
        elif code:
            source_type = "text"
            code_content, lang = self.parse_code_block(code)
            if not lang:
                lang = "txt"
            data = code_content

        async def send_reply(content=None, embed=None, file=None):
            await interaction.followup.send(content=content, embed=embed, file=file)

        if not source_type:
            await self.send_no_code_embed(send_reply)
            return

        await self.process_and_send_clean_result(
            send_reply=send_reply,
            source_type=source_type,
            data=data,
            lang=lang,
            remove_docstrings=remove_docstrings,
            filename_default=f"code.{lang if lang else 'txt'}"
        )

    async def send_no_code_embed(self, send_reply):
        embed = discord.Embed(
            title="❌ No Code Provided",
            description="Please provide code to clean using one of these methods:",
            color=discord.Color.from_str("#e74c3c")
        )
        embed.add_field(
            name="Method 1: Paste code block",
            value="Use the command followed by a code block:\n"
                  "```\n"
                  "!clean \n"
                  "```py\n"
                  "# Your python code here\n"
                  "```\n"
                  "```",
            inline=False
        )
        embed.add_field(
            name="Method 2: Upload a file",
            value="Upload a file (e.g. `app.js`, `main.py`) when running `!clean` or `/clean`.",
            inline=False
        )
        embed.add_field(
            name="Method 3: Slash command argument",
            value="Use `/clean code: [paste code]` or `/clean file: [upload]`.",
            inline=False
        )
        await send_reply(embed=embed)

    async def process_and_send_clean_result(
        self,
        send_reply,
        source_type: str,
        data: any,
        lang: str,
        remove_docstrings: bool,
        filename_default: str
    ):
        try:
            start_time = time.perf_counter()
            
            if source_type == "file":
                attachment = data
                filename = attachment.filename
                if attachment.size > 1024 * 1024:
                    await self.send_error_reply(send_reply, "File too large! Maximum allowed size is 1MB.")
                    return
                
                try:
                    file_bytes = await attachment.read()
                    code_content = file_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        code_content = file_bytes.decode('latin-1')
                    except Exception:
                        await self.send_error_reply(send_reply, "Could not decode file content. Please upload UTF-8 text files.")
                        return
            else:
                filename = filename_default
                code_content = data

            if not code_content.strip():
                await self.send_error_reply(send_reply, "The provided code is empty.")
                return

            cleaned_code, metrics = clean_code(code_content, lang, remove_docstrings)
            elapsed = time.perf_counter() - start_time

            embed = discord.Embed(
                title="✨ Code Cleaned Successfully!",
                color=discord.Color.from_str("#2ecc71"),
                timestamp=discord.utils.utcnow()
            )
            
            display_lang = lang.upper() if lang else "AUTO-DETECTED"
            embed.add_field(name="📄 Language", value=f"`{display_lang}`", inline=True)
            embed.add_field(name="⏱️ Processing Time", value=f"`{elapsed:.3f}s`", inline=True)
            
            metrics_text = (
                f"📊 **Lines**: `{metrics['original_lines']}` ➡️ `{metrics['clean_lines']}` (`-{metrics['lines_removed']}` lines)\n"
                f"💾 **Size**: `{metrics['original_size']} B` ➡️ `{metrics['clean_size']} B` (`-{metrics['bytes_saved']} B`)\n"
                f"📈 **Size Savings**: **{metrics['savings_pct']}%**"
            )
            embed.add_field(name="📈 Metrics Summary", value=metrics_text, inline=False)
            avatar_url = self.bot.user.avatar.url if self.bot.user.avatar else None
            embed.set_footer(text=f"DevStatus Bot • Refactoring helper", icon_url=avatar_url)

            if len(cleaned_code) <= 1900 and source_type != "file":
                highlight_lang = lang if lang else ""
                code_block_message = f"``` {highlight_lang}\n{cleaned_code}\n```"
                await send_reply(embed=embed)
                await send_reply(content=code_block_message)
            else:
                name_part, ext_part = os.path.splitext(filename)
                clean_filename = f"cleaned_{name_part}{ext_part}"
                
                file_stream = io.BytesIO(cleaned_code.encode('utf-8'))
                discord_file = discord.File(file_stream, filename=clean_filename)
                
                await send_reply(embed=embed, file=discord_file)

        except Exception as e:
            await self.send_error_reply(send_reply, f"An error occurred while cleaning the code:\n`{str(e)}`")

    async def send_error_reply(self, send_reply, message: str):
        embed = discord.Embed(
            title="❌ Cleaning Failed",
            description=message,
            color=discord.Color.from_str("#e74c3c")
        )
        await send_reply(embed=embed)

    def parse_prefix_args(self, message_content: str, prefix: str) -> tuple[str, str, bool]:
        content = message_content[len(prefix):].strip()
        if content.lower().startswith("clean"):
            content = content[5:].strip()

        start_idx = content.find("```")
        remove_docstrings = False
        
        if start_idx != -1:
            text_before = content[:start_idx]
            end_idx = content.find("```", start_idx + 3)
            if end_idx != -1:
                text_after = content[end_idx + 3:]
                code_segment = content[start_idx:end_idx + 3]
            else:
                text_after = ""
                code_segment = content[start_idx:]
                
            if "--docstrings" in text_before.lower().split() or "--docstrings" in text_after.lower().split():
                remove_docstrings = True
                
            code_content, lang = self.parse_code_block(code_segment)
            return code_content, lang, remove_docstrings
        else:
            words = content.split()
            if "--docstrings" in [w.lower() for w in words]:
                remove_docstrings = True
                words = [w for w in words if w.lower() != "--docstrings"]
            code_content = " ".join(words)
            return code_content, "", remove_docstrings

    def parse_code_block(self, text: str) -> tuple[str, str]:
        text = text.strip()
        if text.startswith("```"):
            first_newline = text.find("\n")
            if first_newline != -1:
                lang = text[3:first_newline].strip()
                last_triple = text.rfind("```")
                if last_triple > first_newline:
                    code = text[first_newline+1:last_triple].strip()
                    return code, lang
                else:
                    code = text[first_newline+1:].strip()
                    return code, lang
        return text, ""

    def find_code_block_in_text(self, text: str) -> tuple[str, str]:
        start_idx = text.find("```")
        if start_idx == -1:
            return "", ""
            
        first_newline = text.find("\n", start_idx)
        if first_newline == -1:
            return "", ""
            
        lang = text[start_idx+3:first_newline].strip()
        lang = lang.split()[0] if lang else ""
        
        end_idx = text.find("```", first_newline)
        if end_idx == -1:
            code = text[first_newline+1:].strip()
            return code, lang
        else:
            code = text[first_newline+1:end_idx].strip()
            return code, lang

async def setup(bot):
    await bot.add_cog(CleanerCog(bot))
