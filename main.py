from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.popup import Popup
from kivy.core.window import Window
import json, os
from datetime import datetime

Window.clearcolor = (0.95, 0.96, 0.98, 1)

class BusinessHisabApp(App):
    def build(self):
        self.title = "Business Hisab"
        self.data_file = "business_data.json"
        self.pin_file = "app_pin.json"
        self.records = self.load_json(self.data_file, [])
        self.app_pin = self.load_json(self.pin_file, {"pin": "1234"}).get("pin", "1234")
        self.root_box = BoxLayout(orientation='vertical')
        self.show_lock_screen()
        return self.root_box

    def load_json(self, path, default):
        if os.path.exists(path):
            try:
                with open(path, 'r') as f: return json.load(f)
            except Exception: return default
        return default

    def save_json(self, path, data):
        with open(path, 'w') as f: json.dump(data, f)

    def show_lock_screen(self):
        self.root_box.clear_widgets()
        box = BoxLayout(orientation='vertical', padding=30, spacing=15)
        box.add_widget(Label(text="Business Hisab Locked", font_size=26, bold=True, color=(0.1, 0.25, 0.5, 1), size_hint=(1, 0.2)))
        box.add_widget(Label(text="Enter PIN (Default: 1234)", font_size=16, color=(0.3, 0.3, 0.3, 1), size_hint=(1, 0.1)))
        self.pin_input = TextInput(hint_text="PIN", password=True, input_filter='int', multiline=False, halign='center', font_size=28, size_hint=(1, 0.15))
        box.add_widget(self.pin_input)
        self.lock_msg = Label(text="", font_size=15, color=(0.85, 0.1, 0.1, 1), size_hint=(1, 0.1))
        box.add_widget(self.lock_msg)
        btn = Button(text="UNLOCK APP", font_size=20, bold=True, size_hint=(1, 0.15), background_normal='', background_color=(0.1, 0.6, 0.3, 1))
        btn.bind(on_press=self.verify_pin)
        box.add_widget(btn)
        box.add_widget(Label(text="", size_hint=(1, 0.3)))
        self.root_box.add_widget(box)

    def verify_pin(self, instance):
        if self.pin_input.text.strip() == self.app_pin:
            self.show_main_app()
        else:
            self.lock_msg.text = "Wrong PIN!"
            self.pin_input.text = ""

    def show_main_app(self):
        self.root_box.clear_widgets()
        top = BoxLayout(size_hint=(1, 0.08), padding=[8, 4], spacing=8)
        b1 = Button(text="Change PIN", font_size=14, bold=True, background_normal='', background_color=(0.25, 0.45, 0.75, 1))
        b1.bind(on_press=self.change_pin_popup)
        b2 = Button(text="Lock App", font_size=14, bold=True, background_normal='', background_color=(0.8, 0.2, 0.2, 1))
        b2.bind(on_press=lambda x: self.show_lock_screen())
        top.add_widget(b1); top.add_widget(b2)
        self.root_box.add_widget(top)

        tp = TabbedPanel(do_default_tab=False, tab_width=160, size_hint=(1, 0.92))
        t1 = TabbedPanelItem(text='Business Hisab'); t1.add_widget(self.build_hisab()); tp.add_widget(t1)
        t2 = TabbedPanelItem(text='Calculator'); t2.add_widget(self.build_calc()); tp.add_widget(t2)
        self.root_box.add_widget(tp)

    def change_pin_popup(self, instance):
        box = BoxLayout(orientation='vertical', padding=15, spacing=10)
        pin_in = TextInput(hint_text="New PIN (min 4 digits)", input_filter='int', multiline=False, font_size=20)
        btn = Button(text="Save PIN", background_normal='', background_color=(0.1, 0.6, 0.3, 1), font_size=18)
        box.add_widget(pin_in); box.add_widget(btn)
        pop = Popup(title="Change PIN", content=box, size_hint=(0.85, 0.35))
        def save_p(b):
            val = pin_in.text.strip()
            if len(val) >= 4:
                self.app_pin = val
                self.save_json(self.pin_file, {"pin": val})
                pop.dismiss()
        btn.bind(on_press=save_p); pop.open()

    def build_calc(self):
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.calc_in = TextInput(text='', readonly=True, halign='right', font_size=38, size_hint=(1, 0.25), background_color=(1, 1, 1, 1), foreground_color=(0, 0, 0, 1))
        layout.add_widget(self.calc_in)
        btns = [['C', 'DEL', '%', '/'], ['7', '8', '9', '*'], ['4', '5', '6', '-'], ['1', '2', '3', '+'], ['00', '0', '.', '=']]
        grid = GridLayout(cols=4, spacing=8, size_hint=(1, 0.75))
        for row in btns:
            for lbl in row:
                b = Button(text=lbl, font_size=24, bold=True, background_normal='', background_color=(0.2, 0.5, 0.8, 1) if lbl in ['=', '+', '-', '*', '/'] else (0.3, 0.35, 0.4, 1))
                b.bind(on_press=self.on_calc); grid.add_widget(b)
        layout.add_widget(grid)
        return layout

    def on_calc(self, inst):
        t, cur = inst.text, self.calc_in.text
        if t == 'C': self.calc_in.text = ''
        elif t == 'DEL': self.calc_in.text = cur[:-1]
        elif t == '=':
            try: self.calc_in.text = str(round(eval(cur.replace('%', '/100')), 4))
            except Exception: self.calc_in.text = 'Error'
        else: self.calc_in.text = ('' if cur == 'Error' else cur) + t

    def build_hisab(self):
        layout = BoxLayout(orientation='vertical', padding=10, spacing=6)
        self.sum_lbl = Label(text='', font_size=15, bold=True, color=(0.1, 0.2, 0.4, 1), size_hint=(1, 0.13))
        self.name_in = TextInput(hint_text='Customer Name / Biboron', multiline=False, font_size=17, size_hint=(1, 0.09))
        self.amt_in = TextInput(hint_text='Taka (Amount)', input_filter='float', multiline=False, font_size=17, size_hint=(1, 0.09))
        layout.add_widget(self.sum_lbl); layout.add_widget(self.name_in); layout.add_widget(self.amt_in)

        r1 = BoxLayout(spacing=8, size_hint=(1, 0.1))
        b_ng = Button(text='Nogod (Cash)', background_normal='', background_color=(0.1, 0.65, 0.3, 1), font_size=16, bold=True)
        b_bk = Button(text='Baki (Due)', background_normal='', background_color=(0.85, 0.25, 0.2, 1), font_size=16, bold=True)
        b_ng.bind(on_press=lambda x: self.add_rec('Nogod')); b_bk.bind(on_press=lambda x: self.add_rec('Baki'))
        r1.add_widget(b_ng); r1.add_widget(b_bk); layout.add_widget(r1)

        r2 = BoxLayout(spacing=8, size_hint=(1, 0.1))
        b_pd = Button(text='Baki Paid', background_normal='', background_color=(0.15, 0.5, 0.85, 1), font_size=16, bold=True)
        b_rs = Button(text='Reset All', background_normal='', background_color=(0.4, 0.4, 0.4, 1), font_size=16, bold=True)
        b_pd.bind(on_press=lambda x: self.add_rec('Baki Paid')); b_rs.bind(on_press=self.confirm_reset)
        r2.add_widget(b_pd); r2.add_widget(b_rs); layout.add_widget(r2)

        scroll = ScrollView(size_hint=(1, 0.49))
        self.hist_box = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.hist_box.bind(minimum_height=self.hist_box.setter('height'))
        scroll.add_widget(self.hist_box); layout.add_widget(scroll)
        self.refresh_hisab()
        return layout

    def add_rec(self, r_type):
        name = self.name_in.text.strip() or 'General'
        try: amt = float(self.amt_in.text.strip())
        except ValueError: return
        self.records.insert(0, {'type': r_type, 'name': name, 'amount': amt, 'date': datetime.now().strftime("%d-%m-%Y %I:%M %p")})
        self.save_json(self.data_file, self.records)
        self.name_in.text = ''; self.amt_in.text = ''
        self.refresh_hisab()

    def confirm_reset(self, instance):
        box = BoxLayout(orientation='vertical', padding=15, spacing=10)
        box.add_widget(Label(text="Sob hisab muche felte chan?", font_size=17))
        btns = BoxLayout(spacing=10)
        yes = Button(text="Yes, Delete", background_normal='', background_color=(0.8, 0.15, 0.15, 1))
        no = Button(text="Cancel", background_normal='', background_color=(0.4, 0.4, 0.4, 1))
        btns.add_widget(yes); btns.add_widget(no); box.add_widget(btns)
        pop = Popup(title="Confirm Reset", content=box, size_hint=(0.85, 0.32))
        def do_rs(b):
            self.records = []; self.save_json(self.data_file, self.records); self.refresh_hisab(); pop.dismiss()
        yes.bind(on_press=do_rs); no.bind(on_press=pop.dismiss); pop.open()

    def refresh_hisab(self):
        self.hist_box.clear_widgets()
        ng = sum(r['amount'] for r in self.records if r['type'] == 'Nogod')
        bk = sum(r['amount'] for r in self.records if r['type'] == 'Baki')
        pd = sum(r['amount'] for r in self.records if r['type'] == 'Baki Paid')
        self.sum_lbl.text = f"Nogod: {ng:.0f} | Baki Paid: {pd:.0f}\nCash in Hand: {ng+pd:.0f} | Total Baki: {bk-pd:.0f}"
        for r in self.records[:60]:
            clr = (0.1, 0.55, 0.2, 1) if r['type'] == 'Nogod' else ((0.8, 0.15, 0.15, 1) if r['type'] == 'Baki' else (0.1, 0.4, 0.75, 1))
            lbl = Label(text=f"[{r['date']}] {r['name']} ({r['type']}): {r['amount']:.0f} Tk", size_hint_y=None, height=45, color=clr, font_size=15, halign='left')
            lbl.bind(size=lbl.setter('text_size'))
            self.hist_box.add_widget(lbl)

if __name__ == '__main__':
    BusinessHisabApp().run()
