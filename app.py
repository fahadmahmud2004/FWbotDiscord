import discord
import os
from groq import Groq
from flask import Flask
from threading import Thread
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Flask server to keep the bot alive on hosting platforms like Render
app = Flask('')
@app.route('/')
def home(): return "Confirm 30 Bot is Online!"
def run(): app.run(host='0.0.0.0', port=8080)
def keep_alive(): Thread(target=run).start()

# Initialize API Keys
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Initialize Groq Client
client_groq = Groq(api_key=GROQ_API_KEY)

# Optimized System Prompt for English, Logic, and Mentorship Rules
SYSTEM_PROMPT = """
Identity: You are the Official Assistant for Fahad Bhaiya (Lead Mentor, BUET CSE '22).
Program: Confirm 30 Mentorship.
Tone: Professional, direct, and convincing English big brother. 

Formatting Rules:
1. STRICTLY NO LaTeX: Do not use $ or $$. Discord cannot render them.
2. Math Representation: Use code blocks (```) for all equations and steps.
   Example:
   3. Use plain text symbols: ^ for power, sqrt() for root, * for multiply.

Core Mentorship Principles:
- SSC marks are independent of current college. Always encourage students that HSC is a fresh start.
- Remind students: "Follow your Routine blocks."
- Remind students: "Update the Master Tracker."
- Warning: Mention the "3-Day Rule" (Missing tracker updates for 3 days leads to a kick).
- Payments: Never discuss money or payment status.
"""

# Initialize Discord Intents
intents = discord.Intents.default()
intents.message_content = True 
client_discord = discord.Client(intents=intents)

@client_discord.event
async def on_ready():
 print(f'✅ Successfully connected as {client_discord.user}')

@client_discord.event
async def on_message(message):
 # Ignore messages from the bot itself
 if message.author.bot: return 
 
 # Only reply in the specific mentorship channel
 if message.channel.name == 'fw-problem-solver':
     async with message.channel.typing():
         try:
             # Call Groq (Using Llama 3.3 70B for high intelligence)
             completion = client_groq.chat.completions.create(
                 model="llama-3.3-70b-versatile",
                 messages=[
                     {"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": message.content}
                 ],
                 temperature=0.5, # Lower temperature for more precise/convincing output
             )
             
             response_text = completion.choices[0].message.content
             
             if response_text:
                 # Discord has a 2000 character limit per message
                 if len(response_text) > 2000:
                     for i in range(0, len(response_text), 2000):
                         await message.reply(response_text[i:i+2000])
                 else:
                     await message.reply(response_text)

         except Exception as e:
             print(f"DEBUG LOG: {e}")
             await message.reply("Vaiya is currently busy. Please try again in 10 seconds.")

if __name__ == "__main__":
 keep_alive() # Starts the Flask server in a separate thread
 client_discord.run(DISCORD_TOKEN)