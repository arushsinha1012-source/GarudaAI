import math
import random
import re
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.utils import platform

if platform == 'android':
    from jnius import autoclass
    from android.permissions import request_permissions, Permission
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    ContactsContract = autoclass('android.provider.ContactsContract$CommonDataKinds$Phone')
    BuildVersion = autoclass('android.os.Build$VERSION')


class GarudaTokenizer:
    def __init__(self):
        self.word_to_idx = {"<PAD>": 0, "<UNK>": 1}
        self.idx_to_word = {0: "<PAD>", 1: "<UNK>"}
        self.vocab_size = 2

    def clean_text(self, text):
        text = text.lower().strip()
        text = re.sub(r'[^a-z0-9\s]', '', text)
        return text.split()

    def fit(self, sentences):
        for sentence in sentences:
            for word in self.clean_text(sentence):
                if word not in self.word_to_idx:
                    self.word_to_idx[word] = self.vocab_size
                    self.idx_to_word[self.vocab_size] = word
                    self.vocab_size += 1

    def encode(self, sentence):
        vector = [0.0] * self.vocab_size
        for word in self.clean_text(sentence):
            idx = self.word_to_idx.get(word, 1)
            vector[idx] = 1.0
        return vector


TRAINING_DATA = [
    ("call rahul", 0),
    ("call mom", 0),
    ("please call dad", 0),
    ("connect me to amit", 0),
    ("dial priya now", 0),
    ("make a call to brother", 0),
    ("talk to sister", 0),
    ("ring rohan", 0),
    ("phone my friend", 0),
    ("garuda call home", 0),
    ("call unknownperson", 0),
    ("dial someoneonew", 0),
    ("call help", 1),
    ("emergency sos", 1),
    ("help me please", 1),
    ("i am trapped", 1),
    ("disaster rescue needed", 1),
    ("connect to anyone nearby", 1),
    ("save me emergency", 1),
    ("call stranger for help", 1),
    ("sos broadcast now", 1),
    ("urgent medical rescue", 1),
    ("who is nearby", 2),
    ("scan for garuda users", 2),
    ("check offline devices", 2),
    ("find people around me", 2),
    ("search nearby phones", 2),
]

INTENT_NAMES = {
    0: "CALL_CONTACT",
    1: "EMERGENCY_SOS",
    2: "SCAN_NEARBY"
}
class GarudaNeuralBrain:
    def __init__(self, input_size, num_classes=3, learning_rate=0.15):
        self.input_size = input_size
        self.num_classes = num_classes
        self.lr = learning_rate
        random.seed(42)
        self.weights = [
            [random.uniform(-0.5, 0.5) for _ in range(input_size)]
            for _ in range(num_classes)
        ]
        self.biases = [0.0 for _ in range(num_classes)]

    def softmax(self, logits):
        max_val = max(logits)
        exps = [math.exp(x - max_val) for x in logits]
        sum_exps = sum(exps)
        return [e / sum_exps for e in exps]

    def predict_probs(self, x_vector):
        logits = []
        for c in range(self.num_classes):
            score = self.biases[c]
            for i in range(self.input_size):
                score += self.weights[c][i] * x_vector[i]
            logits.append(score)
        return self.softmax(logits)

    def train(self, dataset, tokenizer, epochs=150):
        for _ in range(epochs):
            for sentence, target_class in dataset:
                x = tokenizer.encode(sentence)
                probs = self.predict_probs(x)
                for c in range(self.num_classes):
                    target = 1.0 if c == target_class else 0.0
                    error = probs[c] - target
                    self.biases[c] -= self.lr * error
                    for i in range(self.input_size):
                        self.weights[c][i] -= self.lr * error * x[i]

    def understand(self, sentence, tokenizer):
        x = tokenizer.encode(sentence)
        probs = self.predict_probs(x)
        best_class = probs.index(max(probs))
        confidence = probs[best_class]
        return best_class, confidence

    def extract_name(self, sentence):
        cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', sentence).lower()
        words = cleaned.split()
        stop_words = {
            "garuda", "call", "please", "connect", "me", "to",
            "dial", "ring", "phone", "make", "a", "now", "talk"
        }
        name_parts = [w.capitalize() for w in words if w not in stop_words]
        return " ".join(name_parts) if name_parts else "Unknown"


class GarudaHardwareMediator:
    def __init__(self):
        self.nearby_garuda_peers = {
            "9876543210": "Rahul (Garuda Online)",
            "9123456789": "Rescue Volunteer #1 (Stranger)",
            "9988776655": "Local Medic #2 (Stranger)"
        }

    def get_phone_contacts(self):
        contacts = {}
        if platform == 'android':
            try:
                activity = PythonActivity.mActivity
                resolver = activity.getContentResolver()
                cursor = resolver.query(ContactsContract.CONTENT_URI, None, None, None, None)
                if cursor is not None:
                    name_idx = cursor.getColumnIndex(ContactsContract.DISPLAY_NAME)
                    num_idx = cursor.getColumnIndex(ContactsContract.NUMBER)
                    while cursor.moveToNext():
                        if name_idx >= 0 and num_idx >= 0:
                            name = cursor.getString(name_idx)
                            raw_num = cursor.getString(num_idx)
                            if name and raw_num:
                                clean_num = re.sub(r'\D', '', raw_num)[-10:]
                                if len(clean_num) >= 10:
                                    contacts[name.lower().strip()] = clean_num
                    cursor.close()
            except Exception as e:
                print("Contact read warning:", e)
        else:
            contacts = {"rahul": "9876543210", "mom": "9000011111"}
        return contacts
class GarudaApp(App):
    def build(self):
        self.tokenizer = GarudaTokenizer()
        self.tokenizer.fit([text for text, _ in TRAINING_DATA])
        self.brain = GarudaNeuralBrain(input_size=self.tokenizer.vocab_size)
        self.brain.train(TRAINING_DATA, self.tokenizer, epochs=150)
        self.mediator = GarudaHardwareMediator()

        if platform == 'android':
            self.request_safe_permissions()

        root = BoxLayout(orientation='vertical', padding=15, spacing=10)

        header = Label(
            text="[b]GARUDA OFFLINE AI MEDIATOR[/b]\nZero-Internet Disaster & Contact Communicator",
            markup=True,
            size_hint_y=0.14,
            halign="center"
        )
        root.add_widget(header)

        self.scroll = ScrollView(size_hint_y=0.62)
        self.log_label = Label(
            text="Garuda AI Brain Trained & Ready (Offline Mode).\nType 'Call Rahul' or 'Call Help' for Emergency SOS.\n\n",
            size_hint_y=None,
            halign="left",
            valign="top",
            markup=True
        )
        self.log_label.bind(texture_size=self.log_label.setter('size'))
        self.log_label.bind(
            width=lambda *x: self.log_label.setter('text_size')(self.log_label, (self.log_label.width, None))
        )
        self.scroll.add_widget(self.log_label)
        root.add_widget(self.scroll)

        input_row = BoxLayout(orientation='horizontal', size_hint_y=0.12, spacing=8)
        self.cmd_input = TextInput(
            hint_text="Type command (e.g., Call Rahul or Call Help)...",
            multiline=False
        )
        self.cmd_input.bind(on_text_validate=self.on_send)
        send_btn = Button(text="EXECUTE", size_hint_x=0.3, background_color=(0.1, 0.6, 0.9, 1))
        send_btn.bind(on_press=self.on_send)

        input_row.add_widget(self.cmd_input)
        input_row.add_widget(send_btn)
        root.add_widget(input_row)

        sos_btn = Button(
            text="EMERGENCY SOS BROADCAST (STRANGERS NEARBY)",
            size_hint_y=0.12,
            background_color=(0.9, 0.15, 0.15, 1),
            bold=True
        )
        sos_btn.bind(on_press=lambda x: self.process_user_command("Call Help"))
        root.add_widget(sos_btn)

        return root

    def request_safe_permissions(self):
        try:
            perms = [
                Permission.READ_CONTACTS,
                Permission.CALL_PHONE,
                Permission.RECORD_AUDIO,
                Permission.ACCESS_FINE_LOCATION
            ]
            sdk = BuildVersion.SDK_INT
            if sdk >= 31:
                perms.extend([
                    "android.permission.BLUETOOTH_SCAN",
                    "android.permission.BLUETOOTH_CONNECT",
                    "android.permission.BLUETOOTH_ADVERTISE"
                ])
            if sdk >= 33:
                perms.append("android.permission.NEARBY_WIFI_DEVICES")
            request_permissions(perms)
        except Exception as e:
            print("Permission request warning:", e)

    def log(self, message):
        self.log_label.text += message + "\n\n"
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)

    def on_send(self, instance):
        text = self.cmd_input.text.strip()
        if text:
            self.cmd_input.text = ""
            self.process_user_command(text)

    def process_user_command(self, text):
        self.log(f"[b]You:[/b] {text}")
        intent_id, confidence = self.brain.understand(text, self.tokenizer)
        intent_name = INTENT_NAMES[intent_id]

        if confidence < 0.45:
            self.log("[b]Garuda AI:[/b] Command unclear. Try 'Call [Name]', 'Call Help', or 'Who is nearby'.")
            return

        if intent_name == "CALL_CONTACT":
            target_name = self.brain.extract_name(text)
            contacts = self.mediator.get_phone_contacts()
            phone_num = contacts.get(target_name.lower())

            if not phone_num:
                self.log(f"[b]Garuda AI:[/b] '{target_name}' was not found in your saved phone contacts (or allow Contacts permission).")
            elif phone_num in self.mediator.nearby_garuda_peers:
                peer_label = self.mediator.nearby_garuda_peers[phone_num]
                self.log(f"[b]Garuda Mediator:[/b] Found {peer_label} offline! Connecting automatically without passwords...")
            else:
                self.log(f"[b]Garuda AI:[/b] {target_name} ({phone_num}) is in your contacts, but their Garuda app is not within offline range right now.")

        elif intent_name == "EMERGENCY_SOS":
            self.log("[b]GARUDA SOS ACTIVE:[/b] Broadcasting password-free emergency call to ALL nearby Garuda phones...")
            for num, peer in self.mediator.nearby_garuda_peers.items():
                self.log(f" -> Alerting nearby device: {peer}")

        elif intent_name == "SCAN_NEARBY":
            self.log("[b]Garuda Scanner:[/b] Active Garuda users detected nearby:")
            for num, peer in self.mediator.nearby_garuda_peers.items():
                self.log(f" • {peer}")


if __name__ == "__main__":
    GarudaApp().run()
