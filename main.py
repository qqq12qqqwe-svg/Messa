import threading
import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView

# После публикации сервера вставь сюда его HTTPS-адрес без / в конце.
SERVER_URL = "https://messa-chat-server.onrender.com"
# Вставь сюда FELIAL_ROOM_KEY из настроек сервера.
ROOM_KEY = "QiMxBu7KpDoZGHJo3FeMQB1P7sofc67B3svXEw4alpM="

BG = (0.055, 0.075, 0.105, 1)
PANEL = (0.10, 0.14, 0.19, 1)
ACCENT = (0.20, 0.55, 0.88, 1)
TEXT = (0.92, 0.95, 1, 1)
MUTED = (0.62, 0.69, 0.78, 1)

class MessaApp(App):
    def build(self):
        Window.clearcolor = BG
        self.last_id = 0
        self.busy = False

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        header = BoxLayout(size_hint_y=None, height=dp(52))
        title = Label(text="[b]Messa[/b]", markup=True, font_size="25sp",
                      color=TEXT, halign="left")
        header.add_widget(title)
        self.status = Label(text="Подключение...", color=MUTED, size_hint_x=None, width=dp(125))
        header.add_widget(self.status)
        root.add_widget(header)

        self.name_input = TextInput(
            hint_text="Твоё имя", multiline=False, size_hint_y=None,
            height=dp(46), background_color=PANEL, foreground_color=TEXT,
            hint_text_color=MUTED, padding=dp(12)
        )
        root.add_widget(self.name_input)

        self.scroll = ScrollView()
        self.messages_box = BoxLayout(orientation="vertical", size_hint_y=None,
                                      spacing=dp(7), padding=dp(3))
        self.messages_box.bind(minimum_height=self.messages_box.setter("height"))
        self.scroll.add_widget(self.messages_box)
        root.add_widget(self.scroll)

        composer = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(7))
        self.message_input = TextInput(
            hint_text="Сообщение...", multiline=False, background_color=PANEL,
            foreground_color=TEXT, hint_text_color=MUTED, padding=dp(12)
        )
        self.message_input.bind(on_text_validate=lambda *_: self.send_message())
        composer.add_widget(self.message_input)
        send = Button(text="➤", size_hint_x=None, width=dp(55),
                      background_normal="", background_color=ACCENT,
                      color=TEXT, font_size="22sp")
        send.bind(on_press=lambda *_: self.send_message())
        composer.add_widget(send)
        root.add_widget(composer)

        if "YOUR-SERVER" in SERVER_URL or "PASTE_YOUR" in ROOM_KEY:
            self.status.text = "Нужна настройка"
            self.add_notice("Сначала укажи адрес сервера и код комнаты в main.py.")
        else:
            Clock.schedule_once(lambda dt: self.poll_messages(), 1)
            Clock.schedule_interval(lambda dt: self.poll_messages(), 3)
        return root

    def add_notice(self, text):
        label = Label(text=text, color=MUTED, size_hint_y=None,
                      height=dp(55), text_size=(None, None))
        self.messages_box.add_widget(label)

    def poll_messages(self):
        if self.busy:
            return
        self.busy = True
        threading.Thread(target=self._poll_worker, daemon=True).start()

    def _poll_worker(self):
        try:
            r = requests.get(
                SERVER_URL + "/messages",
                headers={"X-Room-Key": ROOM_KEY},
                params={"after": self.last_id},
                timeout=12
            )
            r.raise_for_status()
            items = r.json()
            Clock.schedule_once(lambda dt: self._show_messages(items), 0)
            Clock.schedule_once(lambda dt: self._set_status("В сети"), 0)
        except Exception:
            Clock.schedule_once(lambda dt: self._set_status("Нет связи"), 0)
        finally:
            self.busy = False

    def _set_status(self, value):
        self.status.text = value

    def _show_messages(self, items):
        for item in items:
            self.last_id = max(self.last_id, item["id"])
            label = Label(
                text=f'[b]{item["nickname"]}[/b]\n{item["body"]}',
                markup=True, color=TEXT, halign="left", valign="middle",
                size_hint_y=None, height=dp(65),
                text_size=(self.root.width - dp(45), None)
            )
            label.canvas.before.clear()
            self.messages_box.add_widget(label)
        if items:
            self.scroll.scroll_y = 0

    def send_message(self):
        nickname = self.name_input.text.strip()
        body = self.message_input.text.strip()
        if not nickname or not body:
            self.status.text = "Введи имя и текст"
            return
        self.message_input.text = ""
        threading.Thread(target=self._send_worker,
                         args=(nickname, body), daemon=True).start()

    def _send_worker(self, nickname, body):
        try:
            r = requests.post(
                SERVER_URL + "/messages",
                headers={"X-Room-Key": ROOM_KEY},
                json={"nickname": nickname, "body": body},
                timeout=12
            )
            r.raise_for_status()
            item = r.json()
            Clock.schedule_once(lambda dt: self._show_messages([item]), 0)
            Clock.schedule_once(lambda dt: self._set_status("В сети"), 0)
        except Exception:
            Clock.schedule_once(lambda dt: self._set_status("Не отправлено"), 0)

if __name__ == "__main__":
    MessaApp().run()
