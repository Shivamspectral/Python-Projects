import tkinter as tk
from tkinter import font
import random
import math

root = tk.Tk()
root.geometry('520x700')
root.title('Success Calculator')
root.configure(bg='#f5f4f0')
root.resizable(False, False)

# ── Colors ──────────────────────────────────────────────
BG        = '#f5f4f0'
CARD      = '#ffffff'
GREEN     = '#1D9E75'
GREEN_DK  = '#0F6E56'
TEXT      = '#111111'
MUTED     = '#888888'
SUBTLE    = '#f8f7f4'
BORDER    = '#e5e3de'
RED       = '#c0392b'

# ── Fonts ────────────────────────────────────────────────
F_LABEL  = ('Helvetica', 9,  'bold')
F_ENTRY  = ('Courier',   12)
F_BTN    = ('Helvetica', 11, 'bold')
F_SMALL  = ('Helvetica', 9)
F_BIG    = ('Courier',   42, 'bold')
F_SUB    = ('Courier',   18)
F_CHIP_L = ('Helvetica', 8,  'bold')
F_CHIP_V = ('Courier',   11, 'bold')
F_VERDICT= ('Helvetica', 10)
F_HERO   = ('Helvetica', 8,  'bold')
F_TITLE  = ('Helvetica', 22, 'bold')

# ── Helpers ──────────────────────────────────────────────
def make_card(parent, pady=(0, 0)):
    f = tk.Frame(parent, bg=CARD, bd=0, highlightthickness=1,
                 highlightbackground=BORDER, highlightcolor=BORDER)
    f.pack(fill='x', padx=24, pady=pady)
    return f

def label_upper(parent, text, fg=MUTED):
    tk.Label(parent, text=text.upper(), font=F_LABEL,
             bg=parent['bg'], fg=fg, anchor='w').pack(fill='x', padx=14, pady=(10, 2))

def make_entry(parent, var):
    e = tk.Entry(parent, textvariable=var, font=F_ENTRY,
                 bg=SUBTLE, fg=TEXT, relief='flat', bd=0,
                 insertbackground=GREEN, highlightthickness=1,
                 highlightbackground=BORDER, highlightcolor=GREEN)
    e.pack(fill='x', padx=14, pady=(0, 10), ipady=6)
    return e

def make_error(parent, textvariable):
    return tk.Label(parent, textvariable=textvariable, font=F_SMALL,
                    bg=parent['bg'], fg=RED, anchor='w')

# ── State ────────────────────────────────────────────────
v_name   = tk.StringVar()
v_work   = tk.StringVar()
v_desire = tk.IntVar(value=70)
v_skills = tk.StringVar()
v_sleep  = tk.StringVar()

err_name  = tk.StringVar()
err_work  = tk.StringVar()
err_skills= tk.StringVar()
err_sleep = tk.StringVar()

desire_label_var = tk.StringVar(value='70')

# ── Header ───────────────────────────────────────────────
hdr = tk.Frame(root, bg=BG)
hdr.pack(fill='x', padx=24, pady=(24, 4))
tk.Label(hdr, text='LIFE ANALYTICS', font=F_HERO, bg=BG, fg=MUTED).pack(anchor='w')

title_f = tk.Frame(hdr, bg=BG)
title_f.pack(anchor='w')
tk.Label(title_f, text='Your ', font=F_TITLE, bg=BG, fg=TEXT).pack(side='left')
tk.Label(title_f, text='success', font=F_TITLE, bg=BG, fg=GREEN).pack(side='left')
tk.Label(title_f, text=' calculator', font=F_TITLE, bg=BG, fg=TEXT).pack(side='left')

# ── Name ─────────────────────────────────────────────────
c1 = make_card(root, pady=(12, 4))
label_upper(c1, 'Your Name')
make_entry(c1, v_name)
err_name_lbl = make_error(c1, err_name)
err_name_lbl.pack(fill='x', padx=14)

# ── Work ─────────────────────────────────────────────────
c2 = make_card(root, pady=(4, 4))
label_upper(c2, 'Hours you work daily')
make_entry(c2, v_work)
err_work_lbl = make_error(c2, err_work)
err_work_lbl.pack(fill='x', padx=14)

# ── Desire slider ────────────────────────────────────────
c3 = make_card(root, pady=(4, 4))
label_upper(c3, 'Desire to succeed (1–100)')
sl_row = tk.Frame(c3, bg=CARD)
sl_row.pack(fill='x', padx=14, pady=(0, 10))

def on_slider(val):
    desire_label_var.set(str(int(float(val))))

sl = tk.Scale(sl_row, from_=1, to=100, orient='horizontal',
              variable=v_desire, command=on_slider,
              bg=CARD, fg=GREEN, troughcolor=SUBTLE,
              highlightthickness=0, bd=0, showvalue=False,
              sliderlength=18, width=6)
sl.pack(side='left', fill='x', expand=True)
tk.Label(sl_row, textvariable=desire_label_var, font=('Courier', 12, 'bold'),
         bg=CARD, fg=GREEN, width=4, anchor='e').pack(side='right')

# ── Skills ───────────────────────────────────────────────
c4 = make_card(root, pady=(4, 4))
label_upper(c4, 'Skills you\'re developing (0–20)')
make_entry(c4, v_skills)
err_skills_lbl = make_error(c4, err_skills)
err_skills_lbl.pack(fill='x', padx=14)

# ── Sleep ────────────────────────────────────────────────
c5 = make_card(root, pady=(4, 4))
label_upper(c5, 'Hours of sleep per night (0–12)')
make_entry(c5, v_sleep)
err_sleep_lbl = make_error(c5, err_sleep)
err_sleep_lbl.pack(fill='x', padx=14)

# ── Button ───────────────────────────────────────────────
btn_frame = tk.Frame(root, bg=BG)
btn_frame.pack(fill='x', padx=24, pady=(14, 4))

btn = tk.Button(btn_frame, text='CALCULATE MY SUCCESS',
                font=F_BTN, bg=GREEN, fg='white',
                activebackground=GREEN_DK, activeforeground='white',
                relief='flat', bd=0, cursor='hand2',
                padx=0, pady=12)
btn.pack(fill='x')

# ── Result card ──────────────────────────────────────────
res_card = tk.Frame(root, bg=CARD, bd=0,
                    highlightthickness=1,
                    highlightbackground=BORDER,
                    highlightcolor=BORDER)

res_name_var   = tk.StringVar()
res_pct_var    = tk.StringVar(value='0')
sc_work_var    = tk.StringVar(value='–')
sc_drive_var   = tk.StringVar(value='–')
sc_well_var    = tk.StringVar(value='–')
verdict_var    = tk.StringVar()

def verdict_text(name, pct):
    if pct >= 85:
        return f"{name} is on an exceptional trajectory. With this level of drive and discipline, success isn't a question of if — it's when."
    elif pct >= 65:
        return f"{name} has a solid foundation. Keep stacking efforts and the compounding returns will surprise you."
    elif pct >= 45:
        return f"There's real potential here. A few more intentional hours each day could dramatically shift {name}'s trajectory."
    else:
        return f"Every journey starts somewhere. Small, consistent actions from {name} today build into big results tomorrow."

# ── Animated bar ─────────────────────────────────────────
bar_canvas = None
bar_target  = 0
bar_current = 0

def animate_bar():
    global bar_current
    if bar_canvas is None:
        return
    if bar_current < bar_target:
        bar_current = min(bar_current + 1.5, bar_target)
        w = int(bar_canvas.winfo_width() * bar_current / 100)
        bar_canvas.coords(bar_rect, 0, 0, max(w, 6), 8)
        bar_canvas.itemconfig(bar_rect, fill=GREEN)
        root.after(12, animate_bar)

def build_result_card():
    global bar_canvas, bar_rect
    for w in res_card.winfo_children():
        w.destroy()

    inner = tk.Frame(res_card, bg=CARD)
    inner.pack(fill='x', padx=16, pady=14)

    tk.Label(inner, textvariable=res_name_var, font=F_HERO,
             bg=CARD, fg=MUTED, anchor='w').pack(fill='x')

    pct_row = tk.Frame(inner, bg=CARD)
    pct_row.pack(anchor='w', pady=(4, 0))
    tk.Label(pct_row, textvariable=res_pct_var, font=F_BIG,
             bg=CARD, fg=GREEN).pack(side='left')
    tk.Label(pct_row, text='%', font=F_SUB,
             bg=CARD, fg=MUTED).pack(side='left', anchor='s', pady=(0, 8))

    # Bar
    bar_canvas = tk.Canvas(inner, height=8, bg=SUBTLE,
                           highlightthickness=0, bd=0)
    bar_canvas.pack(fill='x', pady=(6, 12))
    bar_rect = bar_canvas.create_rectangle(0, 0, 0, 8, fill=GREEN, outline='')

    # Chips
    chips_row = tk.Frame(inner, bg=CARD)
    chips_row.pack(fill='x', pady=(0, 10))
    for label, var in [('Work score', sc_work_var),
                       ('Drive',      sc_drive_var),
                       ('Wellness',   sc_well_var)]:
        chip = tk.Frame(chips_row, bg=SUBTLE,
                        highlightthickness=1,
                        highlightbackground=BORDER)
        chip.pack(side='left', expand=True, fill='x', padx=(0, 6))
        tk.Label(chip, text=label.upper(), font=F_CHIP_L,
                 bg=SUBTLE, fg=MUTED).pack(pady=(6, 0))
        tk.Label(chip, textvariable=var, font=F_CHIP_V,
                 bg=SUBTLE, fg=TEXT).pack(pady=(0, 6))

    # Divider
    tk.Frame(inner, bg=BORDER, height=1).pack(fill='x', pady=(0, 10))

    # Verdict
    tk.Label(inner, textvariable=verdict_var, font=F_VERDICT,
             bg=CARD, fg='#555555', wraplength=420,
             justify='left', anchor='w').pack(fill='x')

# ── Calculate ────────────────────────────────────────────
def calculate():
    global bar_target, bar_current
    valid = True

    name = v_name.get().strip()
    if not name:
        err_name.set('Please enter your name.')
        valid = False
    else:
        err_name.set('')

    try:
        work = float(v_work.get().strip())
        assert 0 <= work <= 24
        err_work.set('')
    except:
        err_work.set('Enter a valid number (0–24).')
        valid = False
        work = 0

    desire = v_desire.get()

    try:
        skills = float(v_skills.get().strip())
        assert 0 <= skills <= 20
        err_skills.set('')
    except:
        err_skills.set('Enter a number from 0–20.')
        valid = False
        skills = 0

    try:
        sleep = float(v_sleep.get().strip())
        assert 0 <= sleep <= 12
        err_sleep.set('')
    except:
        err_sleep.set('Enter a valid number (0–12).')
        valid = False
        sleep = 0

    if not valid:
        return

    work_score  = min((work / 10) * 35, 35)
    drive_score = (desire / 100) * 35
    sleep_bonus = 15 if 6 <= sleep <= 9 else (8 if sleep >= 5 else 4)
    skill_bonus = min(skills * 2.5, 15)
    noise       = (random.random() - 0.5) * 4
    raw         = work_score + drive_score + sleep_bonus + skill_bonus + noise
    pct         = int(min(max(raw, 5), 99))

    res_name_var.set(f"{name}'s success score")
    res_pct_var.set(str(pct))
    sc_work_var.set(f"{round(work_score)}/35")
    sc_drive_var.set(f"{round(drive_score)}/35")
    sc_well_var.set(f"{round(sleep_bonus + skill_bonus)}/30")
    verdict_var.set(verdict_text(name, pct))

    build_result_card()
    res_card.pack(fill='x', padx=24, pady=(8, 24))
    root.update_idletasks()

    bar_target  = pct
    bar_current = 0
    root.after(80, animate_bar)

btn.configure(command=calculate)
build_result_card()

root.mainloop()