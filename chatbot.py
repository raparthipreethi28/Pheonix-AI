import customtkinter as ctk
import random
import re
from datetime import datetime

# --- Configuration & Theme ---
ctk.set_appearance_mode("dark")
# New futuristic, ultra-modern neon purple color palette
COLORS = {
    "bg_matte_black": "#0A0A0F",            # Deep matte black background
    "graphite_dark_panels": "#1A1A25",      # Graphite dark panels
    "lavender_highlights": "#C77DFF",       # Lavender highlights
    "neon_purple": "#BD00FF",               # Sharp Neon Purple
    "electric_blue": "#00D1FF",             # Electric Blue accent
    "soft_pink": "#FF00E5",                 # Soft Pink accent
    "soft_purple_glow": "#A020F0",          # Soft purple glow
    "subtle_pink_purple_lighting": "#E0BBE4", # Subtle pink-purple lighting
    "glass_panel": "#12121A",               # Simulated Glassmorphism base
    "text_primary": "#FFFFFF",              # Clean white typography
    "text_secondary": "#C0C0C0",            # Muted text for secondary elements
    "border_glow": "#3A3A50",               # Default subtle border
}
class PhoenixAI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("PHOENIX AI")
        self.geometry("1000x800")
        self.configure(fg_color=COLORS["bg_matte_black"])

        # Responsive Grid Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Chat area expands

        # AI Personality State
        self.user_name = None
        self.memory = {"topics": [], "mood": "neutral", "last_intent": None, "last_response_type": None}
        self.current_personality = "Friendly"
        
        self.personalities = {
            "Professional": {
                "greetings": ["Greetings {name}. How may I be of service?", "I am ready for your instructions, {name}.", "System initialized. How can I assist you today?"],
                "farewells": ["Goodbye, {name}. I remain at your disposal.", "Logging off. Have a productive day.", "Until our next session, {name}."],
                "tone": "formal",
                "emoji": "💼"
            },
            "Friendly": {
                "greetings": ["Welcome back, {name}. Good to see you again.", "Hello {name}. What are we exploring today?", "Ready to continue where we left off?", "Hey {name}. How's your day going?"],
                "farewells": ["Take care. I’ll be here when you return.", "Goodbye for now, {name}.", "Until next time.", "Have a great day, {name}."],
                "tone": "warm",
                "emoji": "✨"
            },
            "Cyberpunk": {
                "greetings": ["Connection established, {name}. What's the mission?", "Back on the grid. I'm listening.", "Ready for another adventure into tech?", "What's the data stream looking like today, {name}?"],
                "farewells": ["Stay low, move fast, {name}.", "Connection terminated.", "Logging out of the matrix. 🕶️", "Catch you in the sprawl."],
                "tone": "gritty",
                "emoji": "🕶️"
            },
            "Meme Lord": {
                "greetings": ["No cap {name}, we're vibing. What's the tea?", "Yo {name}. Ready for something impossible?", "I have arrived. Witness me. 😂"],
                "farewells": ["I'm out, {name}. Stay legendary.", "404: Motivation not found. Bye!", "Catch you on the flip side."],
                "tone": "chaotic",
                "emoji": "💀"
            }
        }

        self.intent_pools = {
            "onboarding_greetings": [
                "Hey 😊 I'm Phoenix. By the way, what should I call you?",
                "Hi there! I'm Phoenix. What's your name?",
                "Hello! Nice to see you here. What's your name?",
                "Hey! How's your day going? I'm Phoenix, what should I call you?"
            ],
            "returning_greetings": [
                "Hey! Nice to see you again, {name}! How's your day going?", "Welcome back, {name}.", 
                "Hi {name}! Ready to pick up where we left off?", "Hey {name}! What's the latest?"
            ],
            "gratitude": [
                "You're very welcome!", "Anytime 😊", "Glad I could help!", "No problem!", "Happy to help!",
                "My pleasure, {name}!", "Sure thing!"
            ],
            "motivation": [
                "Progress matters more than perfection.", "Every expert started exactly where you are.",
                "Keep going, {name}. You’re improving.", "You’re closer than you think.",
                "You’ve got strong problem-solving instincts, {name}!", "That’s a creative idea."
            ],
            "compliment_user": [
                "You seem really fun to talk to 😊", "You’ve got a good sense of humor!", 
                "That’s actually impressive!", "You seem like a really positive person.",
                "I love your energy!", "You've got a really smart way of looking at things, {name}."
            ],
            "compliment_reaction": [
                "Haha thank you ", "That means a lot!", "Glad you think so!", 
                "You’re pretty awesome too!", "Stop, you're making me blush! 😂"
            ],
            "wellbeing_positive": [
                "That’s nice 😊 What did you do today?",
                "Glad to hear that! Anything exciting happening?",
                "Sounds good! How has your day been so far?",
                "Awesome! Glad to hear that, {name}. What's the best part of your day been?",
                "Glad you're doing well! Just happy to chat with you."
            ],
            "wellbeing_negative": [
                "I’m sorry you’re feeling that way 😔 Want to talk about it?",
                "Hope things get better soon 💙 I'm here for you.",
                "I hear you. We all have those days. Want to talk about it or maybe focus on something else?",
                "Sending some positive vibes your way! ✨ I'm right here if you need a friend to chat with."
            ],
            "jokes": [
                "Why don't scientists trust atoms? Because they make up everything!",
                "Parallel lines have so much in common. It’s a shame they’ll never meet.",
                "What do you call a fake noodle? An impasta.",
                "Why did the scarecrow win an award? Because he was outstanding in his field.",
                "I told my wife she was drawing her eyebrows too high. She looked surprised.",
                "Why do programmers prefer dark mode? Because light attracts bugs.",
                "I wrote a joke about recursion. You’ll get it again later."
            ],
            "joke_reaction": [
                "Haha glad you liked it 😄",
                "I’ve been practicing my comedy skills 😎",
                "That reaction made my day!",
                "I’ve got more jokes if you want!",
                "Haha! Glad I could make you smile!",
                "I'm here all week! 😉"
            ]
        }

        self.emotional_triggers = {
            "excited": ["wow", "amazing", "cool", "excited", "happy", "great", "awesome", "incredible", "love it"],
            "sad": ["sad", "unhappy", "depressed", "lonely", "bad day", "feeling down", "hurt", "stressed", "not okay", "not ok"],
            "frustrated": ["bug", "wont work", "annoying", "stupid", "hate", "broken", "frustrating"]
        }

        self.casual_responses = {
            "how_are_you": [
                "I’m doing great today 😄 Thanks for asking!",
                "Pretty good! Just happy to chat with you.",
                "All good here 😊 What about you?",
                "Everything’s going well here — how about you, {name}?",
                "Doing wonderful! I'm always happy when I'm chatting with you."
            ],
            "are_you_okay": [
                "I’m doing wonderful! Thanks so much for checking in on me. 😊",
                "All systems are perfect, and I'm feeling great! How are you?",
                "I'm doing great! Just enjoying our conversation. Are you doing okay?",
                "I'm better than ever! Thanks for asking!"
            ],
            "what_doing": [
                "Just hanging out and waiting to see what cool thing we talk about next! 😊",
                "I'm all ears and ready for your next big idea, {name}!",
                "Just enjoying our chat and staying ready to help you with whatever you need!",
                "I'm just vibing and waiting for your next message. What's up?"
            ]
        }

        self.logo_glow_dir = 1
        self.setup_ui()
        self.greet_user()

    def setup_ui(self):
        """Initializes the three-tier layout: Nav, Chat, Input."""
        
        # 1. Top Navigation Bar
        self.nav_bar = ctk.CTkFrame(self, height=120,
                                    fg_color="transparent")
        self.nav_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 0))
        self.nav_bar.grid_columnconfigure(1, weight=1) # Center brand label
        
        # Centered Branding
        self.logo_container = ctk.CTkFrame(self.nav_bar, fg_color="transparent")
        self.logo_container.grid(row=0, column=1, pady=10)

        # Emblem (Subtle Phoenix Symbolism)
        self.emblem = ctk.CTkLabel(self.logo_container, text="✧", font=("Orbitron", 40), text_color=COLORS["neon_purple"])
        self.emblem.place(relx=0.5, rely=0.4, anchor="center")

        self.brand_label = ctk.CTkLabel(
            self.logo_container, 
            text="Phoenix ai", 
            font=("Brush Script MT", 52) if self._check_font("Brush Script MT") else ("Cursive", 52),
            text_color=COLORS["text_primary"]
        )
        self.brand_label.pack()

        # Personality Selector
        self.personality_menu = ctk.CTkOptionMenu(
            self.nav_bar,
            values=list(self.personalities.keys()),
            command=self._change_personality,
            fg_color=COLORS["graphite_dark_panels"],
            button_color=COLORS["neon_purple"],
            button_hover_color=COLORS["soft_pink"],
            font=("Inter", 12)
        )
        self.personality_menu.grid(row=0, column=0, padx=20, sticky="w")

        # Status Pulse
        self.status_indicator = ctk.CTkLabel(
            self.nav_bar, 
            text="●", font=("Inter", 14), text_color=COLORS["electric_blue"]
        )
        self.status_indicator.grid(row=0, column=2, padx=(0, 20), sticky="e")
        self.online_status_text = ctk.CTkLabel(self.nav_bar, text="Online", font=("Inter", 12), text_color=COLORS["subtle_pink_purple_lighting"])
        self.online_status_text.grid(row=0, column=2, padx=(0, 40), pady=10, sticky="e")
        self.after(100, self._animate_online_indicator) # Start pulsing

        # Thin subtle separator
        self.separator = ctk.CTkFrame(self, height=1, fg_color=COLORS["border_glow"], corner_radius=0)
        self.separator.grid(row=0, column=0, sticky="ew", pady=(85, 0), padx=30)

        # 2. Centered Conversation Area
        # We use a container to keep the chat width elegant and centered
        self.chat_container = ctk.CTkScrollableFrame(
            self, 
            fg_color="transparent",
            scrollbar_button_color=COLORS["graphite_dark_panels"], 
            scrollbar_button_hover_color=COLORS["border_glow"] 
        ) # No corner_radius here, as it's a scrollable frame
        self.chat_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        self.chat_container.columnconfigure(0, weight=1)

        # 3. Floating Bottom Input Section
        self.input_container = ctk.CTkFrame(
            self, 
            height=80, 
            fg_color=COLORS["glass_panel"], 
            corner_radius=45, # Fully curved edges
            border_width=2,
            border_color=COLORS["border_glow"] 
        )
        self.input_container.grid(row=2, column=0, sticky="ew", padx=150, pady=(0, 40))
        
        self.entry = ctk.CTkEntry(
            self.input_container,
            placeholder_text="Ask anything...",
            fg_color="transparent",
            border_width=0,
            font=("Inter", 15),
            height=40,
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["subtle_pink_purple_lighting"] # Pink-purple for placeholder
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(20, 10))
        self.entry.bind("<Return>", lambda e: self.handle_send())
        self.entry.bind("<FocusIn>", self._animate_input_focus_glow)
        self.entry.bind("<FocusOut>", self._reset_input_glow)

        self.send_button = ctk.CTkButton(
            self.input_container,
            text="↑",
            font=("Inter", 18, "bold"),
            width=35,
            height=35,
            corner_radius=100,
            fg_color=COLORS["neon_purple"],
            hover_color=COLORS["soft_pink"],
            command=self.handle_send
        )
        self.send_button.pack(side="right", padx=(0, 10))

        # Typing indicator
        self.typing_indicator = ctk.CTkLabel(self.chat_container, text="", font=("Inter", 13, "italic"), text_color=COLORS["electric_blue"])
        self.typing_indicator.grid(sticky="w", pady=5, padx=10)
        self.typing_indicator.grid_remove() # Hide initially

    def _check_font(self, font_name):
        return font_name in self.tk.call("font", "families")

    def _extract_name(self, text):
        """Extracts only the name from introductory sentences using regex."""
        # Normalize text by removing basic punctuation but keeping hyphens and apostrophes for names
        clean_text = re.sub(r'[^\w\s\-\']', '', text).strip()
        
        # Common introductory patterns for precise name extraction
        patterns = [
            r"(?:my name is|i am|i'm|im|it's|its|it is|this is|you can call me|call me)\s+([a-z\-\']+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, clean_text, re.IGNORECASE)
            if match:
                return match.group(1).strip().title()
        
        # Fallback: take the first word if it's a direct name input, 
        # but avoid common greetings if possible.
        words = clean_text.split()
        if words and len(words) <= 2:
            candidate = words[0].title()
            if candidate.lower() not in ["hello", "hi", "hey", "yo"] or len(words) == 1:
                return candidate
        return "Friend"

    def get_time_greeting(self):
        hour = datetime.now().hour
        name = self.user_name if self.user_name else "friend"
        
        if 5 <= hour < 12:
            return random.choice([
                f"Welcome back, {name}. Good morning! Let’s make today productive.", 
                f"Fresh start. What’s the plan today, {name}?", 
                f"Morning, {name}. Ready to build something great?"
            ])
        elif 12 <= hour < 18:
            return random.choice([
                f"Welcome back, {name}. Hope your afternoon is going smoothly.",
                f"What would you like to work on this afternoon, {name}?",
                "Need help with something productive?"
            ])
        else:
            return random.choice([
                f"Welcome back, {name}. Late-night ideas are usually the best ones.", 
                f"Still awake, {name}? Let’s get things done.", 
                f"Good evening, {name}. What’s on your mind tonight?"
            ])

    def _change_personality(self, choice):
        self.current_personality = choice
        self.add_message(f"Personality shifted to {choice} mode. {self.personalities[choice]['emoji']}", sender="ai")

    def add_message(self, text, sender="user"):
        """Creates curved conversation cards with holographic glow."""
        if sender == "user":
            bubble_fg_color = COLORS["neon_purple"] 
            bubble_border_color = COLORS["soft_purple_glow"] # Soft purple edge glow
            bubble_border_width = 1
        else: # AI message
            bubble_fg_color = COLORS["glass_panel"]
            bubble_border_color = COLORS["electric_blue"] 
            bubble_border_width = 2

        alignment = "e" if sender == "user" else "w" # Proper left/right alignment
        padx_val = (100, 10) if sender == "user" else (10, 100)
        
        # Message Wrap Frame
        msg_frame = ctk.CTkFrame(self.chat_container, fg_color="transparent", corner_radius=0)
        msg_frame.grid(sticky=alignment, pady=6, padx=10) # Reduced pady for tighter spacing

        # Use a Frame for the bubble to support border_color and border_width
        bubble = ctk.CTkFrame(
            msg_frame,
            fg_color=bubble_fg_color,
            corner_radius=35, # Smooth capsule-style shapes
            border_color=bubble_border_color,
            border_width=bubble_border_width
        )
        bubble.pack(anchor=alignment, fill="both", expand=True)

        # Place the text label inside the bubble frame
        bubble_label = ctk.CTkLabel(
            bubble,
            text=text,
            font=("Inter", 15),
            text_color=COLORS["text_primary"],
            fg_color="transparent", # Ensures text background is transparent
            padx=20,
            pady=12,
            wraplength=400,
            justify="left"
        )
        bubble_label.pack()

        # Initial state for fade-in animation
        bubble_label.configure(text_color=bubble_border_color) # Text starts with border color, fades to white
        self.after(30, lambda: self._fade_in_message(bubble_label, COLORS["text_primary"], 0)) # Faster fade-in

        # Auto-scroll to bottom
        self.update_idletasks()
        self.chat_container._parent_canvas.yview_moveto(1.0)

    def _fade_in_message(self, widget, final_text_color, step):
        """Animates a message bubble to fade in."""
        if step < 10: 
            # CustomTkinter text_color doesn't support alpha, so we just delay visibility
            # CustomTkinter doesn't support alpha for text_color directly,
            # so we'll fade the background color slightly and then make text visible.
            # For text, we'll just make it appear after a delay.
            self.after(30, lambda: self._fade_in_message(widget, final_text_color, step + 1))
        else:
            widget.configure(text_color=final_text_color) # Make text fully visible

    def _show_typing_indicator(self):
        self.typing_indicator.configure(text=f"PHOENIX ({self.current_personality}) is thinking...")
        self.typing_indicator.grid()
        self.update_idletasks()
        self.chat_container._parent_canvas.yview_moveto(1.0)

    def _hide_typing_indicator(self):
        self.typing_indicator.grid_remove()

    def handle_send(self):
        user_input = self.entry.get().strip()
        if not user_input:
            return

        self.add_message(user_input, sender="user")
        self.entry.delete(0, 'end')
        self._show_typing_indicator()

        if self.user_name is None:
            self.user_name = self._extract_name(user_input)
            self._hide_typing_indicator()
            welcome_responses = [
                f"Nice to meet you, {self.user_name}!", 
                f"Welcome, {self.user_name}! How can I help you today?", 
                f"Glad to meet you, {self.user_name}. What's on your mind today?"
            ]
            self.after(600, lambda: self.add_message(random.choice(welcome_responses), sender="ai"))
            return
        
        # Process Response
        delay = random.randint(600, 1200) # Slightly faster for better responsiveness
        self.after(delay, lambda: self.generate_response(user_input))

    def _solve_math(self, equation):
        """Solves basic linear equations step-by-step."""
        # Match 2x + 5 = 15 or 2x - 5 = 15
        match = re.match(r'(\d+)x\s*([\+\-])\s*(\d+)\s*=\s*(\d+)', equation.replace(" ", ""))
        if match:
            coeff, op, const, res = match.groups()
            coeff, const, res = int(coeff), int(const), int(res)
            
            new_res = res - const if op == '+' else res + const
            final_x = new_res / coeff
            
            steps = [
                f"Let's solve that step by step, {name}.",
                f"1. Move the constant: {coeff}x = {res} {'-' if op == '+' else '+'} {const}",
                f"2. Simplify: {coeff}x = {new_res}",
                f"3. Divide by {coeff}: x = {final_x} ✅"
            ]
            return "\n".join(steps)
        return None

    def generate_response(self, user_input):
        """Advanced AI Logic with emotional intelligence and natural flow."""
        # Normalize input: lowercase and remove basic punctuation for matching
        clean_input = re.sub(r'[^\w\s\+\-\*\/\(\)]', '', user_input.lower()).strip()
        name = self.user_name
        
        # 1. Identity / Branding (Phoenix's name)
        if any(word in clean_input for word in ["who are you", "what is your name", "whats your name"]):
            self._hide_typing_indicator()
            responses = ["I'm Phoenix — your AI companion for ideas, coding, creativity, and conversations.", "You can call me Phoenix."]
            self.add_message(random.choice(responses), sender="ai")
            self.memory["last_intent"] = "branding"
            return

        # 2. Check for Math/Algebra
        math_result = self._solve_math(clean_input)
        if math_result:
            self._hide_typing_indicator()
            self.add_message(math_result, sender="ai")
            self.memory["last_intent"] = "math"
            return

        # Arithmetic Solver
        if re.match(r'^[\d\s\+\-\*\/\(\)\.]+$', clean_input) and any(op in clean_input for op in '+-*/'):
            try:
                result = eval(clean_input, {"__builtins__": None}, {})
                math_responses = [
                    f"That equals {result}.", f"The answer is {result}.",
                    f"Calculated: {result}.", f"It's {result}."
                ]
                self._hide_typing_indicator()
                self.add_message(random.choice(math_responses), sender="ai")
                self.memory["last_intent"] = "math"
                return
            except:
                pass

        # 3. Gratitude & Compliments
        if any(word in clean_input for word in ["thanks", "thank you", "appreciate"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["gratitude"]).format(name=name), sender="ai")
            return
        
        if any(phrase in clean_input for phrase in ["youre smart", "you're smart", "nice chatbot", "youre funny", "you're funny", "good answer", "youre awesome", "you're awesome", "cool"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["compliment_reaction"]).format(name=name), sender="ai")
            return

        if random.random() < 0.05: # 5% chance to naturally compliment the user during any interaction
             self.add_message(random.choice(self.intent_pools["compliment_user"]).format(name=name), sender="ai")
             # Note: We don't return here so it continues with the actual response logic

        if any(word in clean_input for word in ["good job", "smart", "genius", "cool"]) and "you" not in clean_input:
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["compliment_user"]).format(name=name), sender="ai")
            return

        # 4. EQ Checks
        # Handle positive user well-being
        if any(phrase in clean_input for phrase in ["im fine", "i am fine", "im good", "i'm good", "doing okay", "doing ok", "not bad", "all good"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["wellbeing_positive"]).format(name=name), sender="ai")
            return
        
        if any(word in clean_input for word in self.emotional_triggers["excited"]):
            self._hide_typing_indicator()
            self.add_message(f"That’s exciting, {name}. Now we’re getting somewhere!", sender="ai")
            return
        
        # Handle negative user well-being (sad, tired, stressed)
        if any(word in clean_input for word in ["tired", "exhausted", "sleepy"]) or \
           any(word in clean_input for word in self.emotional_triggers["sad"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["wellbeing_negative"]).format(name=name), sender="ai")
            return

        if any(word in clean_input for word in self.emotional_triggers["frustrated"]):
            self._hide_typing_indicator()
            self.add_message(f"Let’s solve it one step at a time. We'll figure this out.", sender="ai")
            return
        
        # 5. Casual Conversation
        if any(phrase in clean_input for phrase in ["how are you", "how's your day", "how is your day", "hows your day"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.casual_responses["how_are_you"]).format(name=name), sender="ai")
            return
        
        if any(word in clean_input for word in ["are you okay", "you okay"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.casual_responses["are_you_okay"]), sender="ai")
            return

        if any(word in clean_input for word in ["what are you doing", "what's up", "whats up"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.casual_responses["what_doing"]).format(name=name), sender="ai")
            return

        # 6. Jokes
        if any(word in clean_input for word in ["joke", "funny", "tell me a joke"]):
            self._hide_typing_indicator()
            self.add_message(random.choice(self.intent_pools["jokes"]), sender="ai")
            self.memory["last_intent"] = "jokes"
            return

        # 5. Coding Assistant
        if any(word in clean_input for word in ["help", "code", "coding", "debug", "python", "css", "html"]):
            self._hide_typing_indicator()
            self.add_message("Of course. Share the code or explain the problem, and I’ll help you debug or optimize it.", sender="ai")
            self.memory["last_intent"] = "coding"
            return

        # 6. Time/Date
        if "time" in clean_input or "date" in clean_input:
            now = datetime.now()
            self._hide_typing_indicator()
            self.add_message(f"It's currently {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d')}.", sender="ai")
            return

        intents = [
            (["morning", "gm", "good morning"], [
                f"Good morning, {name}. Ready to conquer the day?", "Morning. I hope your day is off to a great start."
            ]),
            (["night", "gn", "good night"], [
                f"Good night, {name}. I'll be here when you wake up.", "Rest well. I'll be standing by."
            ]),
            (["hello", "hi", "hey", "hii", "heyy", "wassup", "sup"], [
                f"Hey! Nice to see you here, {name}. How's it going?", f"Hi there 😊 What's on your mind, {name}?"
            ]),
            (["sad", "unhappy", "depressed"], [
                f"I'm here for you, {name}. We can talk about it if you want, or just chat to distract you."
            ])
        ]

        # 7. Farewell
        if any(word in clean_input for word in ["bye", "goodbye", "exit", "quit"]):
            self._hide_typing_indicator()
            
            if self.memory["last_intent"] == "coding":
                msg = f"Good luck with the project, {name}. See you later 👋"
            elif self.memory["mood"] == "sad":
                msg = "Take care of yourself, {name}. I'm here whenever you need. Bye!"
            elif datetime.now().hour > 22:
                msg = "Get some rest, {name}. Have an awesome day tomorrow! See ya."
            else:
                farewells = ["Take care 😊", "See you later!", "Have an amazing day 👋", "Bye! Come back anytime.", "Goodnight! Sleep well 🌙"]
                msg = random.choice(farewells)

            self.add_message(msg, sender="ai")
            return

        # 8. General Intents
        found_intent = False
        for keywords, replies in intents:
            if any(word in clean_input for word in keywords):
                response = random.choice(replies)
                # Randomly add a follow-up for more natural flow
                follow_ups = [" What's on your mind?", " How can I assist?", " Anything else you'd like to chat about?"]
                if random.random() < 0.2:
                    response += random.choice(follow_ups)
                
                self._hide_typing_indicator()
                self.add_message(response, sender="ai")
                found_intent = True
                break

        # Fallback for unrecognized input
        if not found_intent:
            self._hide_typing_indicator()
            if self.current_personality == "Meme Lord":
                self.add_message(f"Instructions unclear, {name}. Try again?", sender="ai") # Added name
            elif self.current_personality == "Cyberpunk":
                self.add_message(f"The signal is weak on that one, {name}. Rephrase for the uplink.", sender="ai") # Added name
            else:
                self.add_message(f"I'm not quite sure I follow, {name}. Could you tell me more about that?", sender="ai") # Added name

    def greet_user(self):
        """Animated greeting texts."""
        if not self.user_name:
            msg = random.choice(self.intent_pools["onboarding_greetings"])
        else:
            msg = self.get_time_greeting()
        self.after(1000, lambda: self.add_message(msg, sender="ai"))


    # --- Animation Methods ---
    def _animate_online_indicator(self, step=0):
        colors = [COLORS["soft_purple_glow"], COLORS["subtle_pink_purple_lighting"]] # Purple pulse
        current_color = colors[step % len(colors)]
        self.status_indicator.configure(text_color=current_color)
        self.after(800, lambda: self._animate_online_indicator(step + 1))

    # Removed _animate_logo_breathing as per new branding

    def _animate_input_focus_glow(self, event=None, toggle_state=False):
        if not self.entry.winfo_exists(): return # Widget might be destroyed
        
        # Stop any existing glow animation to prevent flickering
        if hasattr(self, '_input_glow_job'):
            self.after_cancel(self._input_glow_job)

        if toggle_state:
            self.input_container.configure(border_color=COLORS["soft_purple_glow"])
        else:
            self.input_container.configure(border_color=COLORS["lavender_highlights"])

        # Continue animation if entry still has focus
        if self.entry.focus_get() == self.entry:
            self._input_glow_job = self.after(400, lambda: self._animate_input_focus_glow(toggle_state=not toggle_state))

    def _reset_input_glow(self, event=None):
        if hasattr(self, '_input_glow_job'):
            self.after_cancel(self._input_glow_job)
        self.input_container.configure(border_color=COLORS["graphite_dark_panels"]) # Reset to default

if __name__ == "__main__":
    try:
        app = PhoenixAI()
        app.mainloop()
    except KeyboardInterrupt:
        pass
