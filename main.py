import flet as ft
import json, os
from datetime import datetime

DATA_FILE = "business_data.json"
PIN_FILE = "app_pin.json"

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r") as f: return json.load(f)
        except Exception: return default
    return default

def save_json(path, data):
    with open(path, "w") as f: json.dump(data, f)

def main(page: ft.Page):
    page.title = "Business Hisab"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 15
    page.scroll = ft.ScrollMode.AUTO

    state = {
        "records": load_json(DATA_FILE, []),
        "pin": load_json(PIN_FILE, {"pin": "1234"}).get("pin", "1234")
    }

    def show_lock():
        page.clean()
        pin_in = ft.TextField(label="Enter PIN (Default: 1234)", password=True, keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.CENTER)
        err_txt = ft.Text("", color="red")

        def unlock(e):
            if pin_in.value.strip() == state["pin"]:
                show_app()
            else:
                err_txt.value = "Wrong PIN! Try again."
                pin_in.value = ""
                page.update()

        page.add(
            ft.Column([
                ft.Container(height=60),
                ft.Text("Business Hisab Locked", size=24, weight="bold", color="blue900"),
                pin_in,
                err_txt,
                ft.ElevatedButton("UNLOCK APP", on_click=unlock, bgcolor="green", color="white", width=250, height=45)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
        )

    def show_app():
        page.clean()

        def open_pin_dialog(e):
            new_pin = ft.TextField(label="New PIN (min 4 digits)", keyboard_type=ft.KeyboardType.NUMBER)
            def save_p(ev):
                if len(new_pin.value.strip()) >= 4:
                    state["pin"] = new_pin.value.strip()
                    save_json(PIN_FILE, {"pin": state["pin"]})
                    dlg.open = False
                    page.update()
            dlg = ft.AlertDialog(
                title=ft.Text("Change App PIN"),
                content=new_pin,
                actions=[ft.TextButton("Save", on_click=save_p)]
            )
            page.overlay.append(dlg)
            dlg.open = True
            page.update()

        top_bar = ft.Row([
            ft.ElevatedButton("Change PIN", on_click=open_pin_dialog, bgcolor="blue700", color="white"),
            ft.ElevatedButton("Lock App", on_click=lambda e: show_lock(), bgcolor="red700", color="white")
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        # --- HISAB TAB ---
        sum_txt = ft.Text("", size=15, weight="bold", color="blue900")
        name_in = ft.TextField(label="Customer Name / Biboron")
        amt_in = ft.TextField(label="Taka (Amount)", keyboard_type=ft.KeyboardType.NUMBER)
        hist_col = ft.Column(spacing=6)

        def refresh_hisab():
            hist_col.controls.clear()
            ng = sum(r["amount"] for r in state["records"] if r["type"] == "Nogod")
            bk = sum(r["amount"] for r in state["records"] if r["type"] == "Baki")
            pd = sum(r["amount"] for r in state["records"] if r["type"] == "Baki Paid")
            sum_txt.value = f"Nogod: {ng:.0f} | Baki Paid: {pd:.0f}\nCash in Hand: {ng+pd:.0f} | Total Baki: {bk-pd:.0f}"
            for r in state["records"][:60]:
                clr = "green800" if r["type"] == "Nogod" else ("red800" if r["type"] == "Baki" else "blue800")
                hist_col.controls.append(ft.Text(f"[{r['date']}] {r['name']} ({r['type']}): {r['amount']:.0f} Tk", color=clr, size=14))
            page.update()

        def add_rec(r_type):
            try:
                val = float(amt_in.value.strip())
            except Exception:
                return
            nm = name_in.value.strip() or "General"
            state["records"].insert(0, {"type": r_type, "name": nm, "amount": val, "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")})
            save_json(DATA_FILE, state["records"])
            name_in.value = ""
            amt_in.value = ""
            refresh_hisab()

        def reset_all(e):
            def do_del(ev):
                state["records"] = []
                save_json(DATA_FILE, [])
                dlg.open = False
                refresh_hisab()
            dlg = ft.AlertDialog(
                title=ft.Text("Confirm Reset"),
                content=ft.Text("Sob hisab muche felte chan?"),
                actions=[
                    ft.TextButton("Yes, Delete", on_click=do_del),
                    ft.TextButton("Cancel", on_click=lambda ev: setattr(dlg, "open", False) or page.update())
                ]
            )
            page.overlay.append(dlg)
            dlg.open = True
            page.update()

        hisab_view = ft.Column([
            sum_txt, name_in, amt_in,
            ft.Row([
                ft.ElevatedButton("Nogod (Cash)", on_click=lambda e: add_rec("Nogod"), bgcolor="green", color="white", expand=True),
                ft.ElevatedButton("Baki (Due)", on_click=lambda e: add_rec("Baki"), bgcolor="red", color="white", expand=True)
            ]),
            ft.Row([
                ft.ElevatedButton("Baki Paid", on_click=lambda e: add_rec("Baki Paid"), bgcolor="blue", color="white", expand=True),
                ft.ElevatedButton("Reset All", on_click=reset_all, bgcolor="grey700", color="white", expand=True)
            ]),
            ft.Divider(),
            hist_col
        ], spacing=10)

        # --- CALCULATOR TAB ---
        calc_in = ft.TextField(value="", read_only=True, text_align=ft.TextAlign.RIGHT, text_size=28)
        def on_calc(e):
            t = e.control.text
            cur = calc_in.value
            if t == "C": calc_in.value = ""
            elif t == "DEL": calc_in.value = cur[:-1]
            elif t == "=":
                try: calc_in.value = str(round(eval(cur.replace("%", "/100")), 4))
                except Exception: calc_in.value = "Error"
            else: calc_in.value = ("" if cur == "Error" else cur) + t
            page.update()

        rows = [["C", "DEL", "%", "/"], ["7", "8", "9", "*"], ["4", "5", "6", "-"], ["1", "2", "3", "+"], ["00", "0", ".", "="]]
        calc_grid = ft.Column(spacing=6)
        for r in rows:
            calc_grid.controls.append(ft.Row([
                ft.ElevatedButton(text=b, on_click=on_calc, expand=True, height=50, bgcolor="blue600" if b in ["=", "+", "-", "*", "/"] else "grey300", color="white" if b in ["=", "+", "-", "*", "/"] else "black") for b in r
            ]))
        calc_view = ft.Column([calc_in, calc_grid], spacing=12)

        tabs = ft.Tabs(
            selected_index=0,
            tabs=[
                ft.Tab(text="Business Hisab", content=ft.Container(hisab_view, padding=10)),
                ft.Tab(text="Calculator", content=ft.Container(calc_view, padding=10))
            ]
        )
        page.add(top_bar, tabs)
        refresh_hisab()

    show_lock()

ft.app(target=main)
