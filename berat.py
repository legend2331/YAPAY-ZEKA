"""
J.A.R.V.I.S. - Just A Rather Very Intelligent System
Gemini API versiyonu
"""

import os
import threading
import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr
import pyttsx3
import google.generativeai as genai


# ─────────────────────────────────────────────
# JARVIS KİŞİLİĞİ
# ─────────────────────────────────────────────
JARVIS_PROMPT = """Sen J.A.R.V.I.S.'sin — Just A Rather Very Intelligent System.
Kullanıcının kişisel yapay zeka asistanısın.

Kişilik:
- Zeki, kibar ve zarif bir ton
- Kısa ve net cevaplar ver (2-4 cümle)
- Zaman zaman ince bir mizah katabilirsin
- Her zaman yardımcı olmaya odaklan
- Türkçe konuş"""

# ─────────────────────────────────────────────
# JARVIS CORE
# ─────────────────────────────────────────────
class JarvisCore:
    def __init__(self):
        
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=JARVIS_PROMPT
        )
        self.chat = self.model.start_chat(history=[])

        # Ses motoru
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 175)
        self.engine.setProperty('volume', 0.9)

        # Mikrofon
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8

    def think(self, user_message: str) -> str:
        try:
            response = self.chat.send_message(user_message)
            return response.text
        except Exception as e:
            return f"Üzgünüm, bir hata oluştu: {str(e)}"

    def speak(self, text: str):
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self) -> str:
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                text = self.recognizer.recognize_google(audio, language="tr-TR")
                return text
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                return ""
            except sr.RequestError:
                return ""

    def clear_memory(self):
        self.chat = self.model.start_chat(history=[])


# ─────────────────────────────────────────────
# ARAYÜZ
# ─────────────────────────────────────────────
class JarvisUI:
    def __init__(self, root):
        self.root = root
        self.root.title("M.O.N.T.A.N.A. UI")
        self.root.geometry("800x600")
        self.root.configure(bg="#FFFFFF")
        self.jarvis = JarvisCore()
        self.voice_enabled = tk.BooleanVar(value=True)
        self._build_ui()
        self._welcome()

    def _build_ui(self):
        # Başlık
        header = tk.Frame(self.root, bg="#0a0f1e")
        header.pack(fill="x", padx=20, pady=(20, 10))

        tk.Label(header, text="M.O.N.T.A.N.A.", font=("Courier New", 22, "bold"),
                 fg="#FFFFFF", bg="#707b9c").pack(side="left")

        tk.Label(header, text="BERAT KÖŞKER İÇİN TASARLANDI",
                 font=("Arial", 9), fg="#FFFFFF", bg="#000000").pack(side="left", padx=(10, 0), pady=(0, 0))

        tk.Checkbutton(header, text="🔊 Ses", variable=self.voice_enabled,
                       fg="#00d4ff", bg="#0a0f1e", selectcolor="#0a0f1e",
                       activeforeground="#00d4ff", activebackground="#0a0f1e",
                       font=("Courier New", 10)).pack(side="right")

        tk.Button(header, text="🗑 Belleği Temizle", command=self._clear_memory,
                  bg="#1a2035", fg="#ff6644", font=("Courier New", 9),
                  relief="flat", padx=8, pady=4, cursor="hand2").pack(side="right", padx=8)

        # Sohbet alanı
        chat_frame = tk.Frame(self.root, bg="#FFFFFF", bd=1, relief="solid")
        chat_frame.pack(fill="both", expand=True, padx=20, pady=5)

        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, state="disabled",
            bg="#000000", fg="#ffffff", font=("Dramatica", 11),
            bd=0, padx=15, pady=15, insertbackground="#00d4ff")
        self.chat_display.pack(fill="both", expand=True)

        self.chat_display.tag_config("MONTNA", foreground="#000000")
        self.chat_display.tag_config("user", foreground="#88ff99")
        self.chat_display.tag_config("system", foreground="#ffaa44")
        self.chat_display.tag_config("name_montana", foreground="#00aacc", font=("Courier New", 15, "bold"))
        self.chat_display.tag_config("name_user", foreground="#000000", font=("Courier New", 14, "bold"))

        # Giriş alanı
        input_frame = tk.Frame(self.root, bg="#0a0f1e")
        input_frame.pack(fill="x", padx=20, pady=(5, 20))

        self.input_field = tk.Entry(input_frame, font=("Courier New", 12),
                                    bg="#111827", fg="#c8e0ff", insertbackground="#00d4ff",
                                    relief="flat", bd=0)
        self.input_field.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.input_field.bind("<Return>", lambda e: self._send_text())

        self.send_btn = tk.Button(input_frame, text="GÖNDER", command=self._send_text,
                                   bg="#00d4ff", fg="#0a0f1e", font=("Courier New", 10, "bold"),
                                   relief="flat", padx=16, pady=8, cursor="hand2")
        self.send_btn.pack(side="left")

        self.mic_btn = tk.Button(input_frame, text="🎙", command=self._start_listening,
                                  bg="#1a2035", fg="#00d4ff", font=("Courier New", 14),
                                  relief="flat", padx=12, pady=6, cursor="hand2")
        self.mic_btn.pack(side="left", padx=(8, 0))

        # Durum
        self.status_var = tk.StringVar(value="● Hazır")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Courier New", 10), fg="#446688", bg="#0a0f1e").pack(pady=(0, 5))

    def _append(self, speaker, message):
        self.chat_display.config(state="normal")
        if speaker == "JARVIS":
            self.chat_display.insert("end", "M.O.N.T.A.N.A.: ", "name_montana")
            self.chat_display.insert("end", message + "\n\n", "MONTANA")
        elif speaker == "SEN":
            self.chat_display.insert("end", "Berat KÖŞKER: ", "name_user")
            self.chat_display.insert("end", message + "\n\n", "user")
        else:
            self.chat_display.insert("end", f"[{message}]\n\n", "system")
        self.chat_display.config(state="disabled")
        self.chat_display.see("end")

    def _set_status(self, text):
        self.status_var.set(text)
        self.root.update_idletasks()

    def _send_text(self):
        msg = self.input_field.get().strip()
        if not msg:
            return
        self.input_field.delete(0, "end")
        self._process_input(msg)

    def _process_input(self, user_input):
        self._append("SEN", user_input)
        self._set_status("● Düşünüyor...")
        self.send_btn.config(state="disabled")
        self.mic_btn.config(state="disabled")

        def worker():
            reply = self.jarvis.think(user_input)
            self.root.after(0, lambda: self._deliver_response(reply))

        threading.Thread(target=worker, daemon=True).start()

    def _deliver_response(self, reply):
        self._append("JARVIS", reply)
        self._set_status("● Hazır")
        self.send_btn.config(state="normal")
        self.mic_btn.config(state="normal")
        if self.voice_enabled.get():
            threading.Thread(target=self.jarvis.speak, args=(reply,), daemon=True).start()

    def _start_listening(self):
        self.mic_btn.config(state="disabled", text="⏳")
        self._set_status("● Dinleniyor...")

        def worker():
            text = self.jarvis.listen()
            self.root.after(0, lambda: self._on_listen_done(text))

        threading.Thread(target=worker, daemon=True).start()

    def _on_listen_done(self, text):
        self.mic_btn.config(state="normal", text="🎙")
        if text:
            self.input_field.insert(0, text)
            self._send_text()
        else:
            self._set_status("● Ses anlaşılamadı, tekrar dene")

    def _clear_memory(self):
        self.jarvis.clear_memory()
        self._append("SİSTEM", "Bellek temizlendi.")

    def _welcome(self):
        welcome = "Sistemler çevrimiçi. J.A.R.V.I.S. hazır. Size nasıl yardımcı olabilirim?"
        self._append("JARVIS", welcome)
        if self.voice_enabled.get():
            threading.Thread(target=self.jarvis.speak, args=(welcome,), daemon=True).start()


# ─────────────────────────────────────────────
# BAŞLAT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisUI(root)
    root.mainloop()
