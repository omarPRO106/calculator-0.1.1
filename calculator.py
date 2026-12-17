from tkinter import *
import ctypes
import os
import sys
import time

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False


def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


if sys.platform.startswith("win"):
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("com.user.custom.calculator.v1")
    except Exception:
        pass

root = Tk()
root.title("آلة حاسبة")
root.geometry("320x460")
root.minsize(300, 420)
root.configure(bg="#f0f0f0")
root.resizable(True, True)

icon_path = resource_path("calc_icon.ico")
if os.path.exists(icon_path):
    try:
        root.iconbitmap(default=icon_path)
    except Exception:
        pass

for i in range(6):
    root.rowconfigure(i, weight=1)
for j in range(4):
    root.columnconfigure(j, weight=1)

e = Entry(root, font=("Arial", 20, "bold"), justify=RIGHT, bg="#ffeaa7", fg="#2d3436", bd=5)
e.grid(row=0, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

ARABIC_DIGITS = {
    "0": "٠",
    "1": "١",
    "2": "٢",
    "3": "٣",
    "4": "٤",
    "5": "٥",
    "6": "٦",
    "7": "٧",
    "8": "٨",
    "9": "٩",
}


def format_dual_digit(digit):
    d = str(digit)
    ar = ARABIC_DIGITS.get(d, "")
    return f"{d} | {ar}" if ar else d


nav_items = []
selected_idx = 0
SELECT_COLOR = "#fdcb6e"


def highlight_selected(new_idx):
    global selected_idx
    if not nav_items:
        return
    prev_btn, prev_frame, _, _, prev_normal, _ = nav_items[selected_idx]
    prev_frame.configure(bg=prev_normal)

    selected_idx = new_idx % len(nav_items)
    cur_btn, cur_frame, _, _, _, _ = nav_items[selected_idx]
    cur_frame.configure(bg=SELECT_COLOR)
    root.update_idletasks()


def move_selection(dx, dy):
    if not nav_items:
        return
    _, _, cur_r, cur_c, _, _ = nav_items[selected_idx]
    best_idx = None
    best_score = None

    for idx, (_, _, r, c, _, _) in enumerate(nav_items):
        if idx == selected_idx:
            continue
        dc = c - cur_c
        dr = r - cur_r

        if dx > 0 and dc <= 0:
            continue
        if dx < 0 and dc >= 0:
            continue
        if dy > 0 and dr <= 0:
            continue
        if dy < 0 and dr >= 0:
            continue

        if dx != 0:
            score = abs(dc) * 10 + abs(dr) * 25
        else:
            score = abs(dr) * 10 + abs(dc) * 25

        if best_score is None or score < best_score:
            best_score = score
            best_idx = idx

    if best_idx is not None:
        highlight_selected(best_idx)


def create_hover_button(
    parent,
    row,
    col,
    text=None,
    image=None,
    command=None,
    hover_color="#0984e3",
    normal_color="#dfe6e9",
    fg="black",
    font=("Arial", 14, "bold"),
    thickness=2,
    rowspan=1,
    columnspan=1,
):
    frame = Frame(parent, bg=normal_color, padx=thickness, pady=thickness)
    frame.grid(
        row=row,
        column=col,
        rowspan=rowspan,
        columnspan=columnspan,
        padx=3,
        pady=3,
        sticky="nsew",
    )
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    if image is not None:
        btn = Button(frame, image=image, command=command, bd=0, bg=normal_color)
    else:
        btn = Button(
            frame,
            text=text,
            font=font,
            bg=normal_color,
            fg=fg,
            command=command,
            bd=0,
        )

    btn.grid(row=0, column=0, sticky="nsew")

    item_index = len(nav_items)

    def on_enter(event):
        global selected_idx
        selected_idx = item_index
        frame.configure(bg=hover_color)

    def on_leave(event):
        if selected_idx == item_index:
            frame.configure(bg=SELECT_COLOR)
        else:
            frame.configure(bg=normal_color)

    for target in (frame, btn):
        target.bind("<Enter>", on_enter)
        target.bind("<Leave>", on_leave)

    nav_items.append((btn, frame, row, col, normal_color, hover_color))
    return btn


def click(num):
    current = e.get()
    if current in ("Error", "لم تزبط معنا", "0") and str(num) in "0123456789.":
        e.delete(0, END)
        e.insert(0, str(num))
    else:
        e.delete(0, END)
        e.insert(0, str(current) + str(num))


def clear():
    e.delete(0, END)


def backspace():
    current = e.get()
    if len(current) > 0:
        new_text = current[:-1]
        e.delete(0, END)
        e.insert(0, new_text)


def equal(event=None):
    try:
        expression = e.get().replace("÷", "/").replace("×", "*")
        allowed_chars = set("0123456789+-*/.() ")
        if not expression or not set(expression).issubset(allowed_chars):
            raise ValueError("Invalid expression")
        res = eval(expression, {"__builtins__": None}, {})
        if isinstance(res, float) and res.is_integer():
            res = int(res)
        e.delete(0, END)
        e.insert(0, str(res))
    except Exception:
        e.delete(0, END)
        e.insert(0, "لم تزبط معنا")


def key_press(event):
    key = event.char
    if key in "0123456789+-./":
        click(key)
    elif key == "*":
        click("×")
    elif key == "/":
        click("÷")
    elif key in ("\r", "="):
        equal()


root.bind("<Key>", key_press)

zero_img_path = resource_path("zero_icon.png")
try:
    zero_img = PhotoImage(file=zero_img_path)
    has_image = True
except Exception:
    has_image = False

num_bg = "#dfe6e9"
op_bg = "#74b9ff"

create_hover_button(
    root,
    row=1,
    col=0,
    columnspan=2,
    text="⌫",
    font=("Arial", 14, "bold"),
    normal_color="#fab1a0",
    hover_color="#e17055",
    fg="white",
    command=backspace,
)
create_hover_button(
    root,
    row=1,
    col=2,
    columnspan=2,
    text="حذف الكل",
    font=("Arial", 14, "bold"),
    normal_color="#ff7675",
    hover_color="#d63031",
    fg="white",
    command=clear,
)

create_hover_button(root, 2, 0, text=format_dual_digit(7), command=lambda: click(7), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 2, 1, text=format_dual_digit(8), command=lambda: click(8), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 2, 2, text=format_dual_digit(9), command=lambda: click(9), hover_color="#0984e3", normal_color=num_bg, thickness=2)

create_hover_button(root, 3, 0, text=format_dual_digit(4), command=lambda: click(4), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 3, 1, text=format_dual_digit(5), command=lambda: click(5), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 3, 2, text=format_dual_digit(6), command=lambda: click(6), hover_color="#0984e3", normal_color=num_bg, thickness=2)

create_hover_button(root, 4, 0, text=format_dual_digit(1), command=lambda: click(1), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 4, 1, text=format_dual_digit(2), command=lambda: click(2), hover_color="#0984e3", normal_color=num_bg, thickness=2)
create_hover_button(root, 4, 2, text=format_dual_digit(3), command=lambda: click(3), hover_color="#0984e3", normal_color=num_bg, thickness=2)

if has_image:
    create_hover_button(root, 5, 0, image=zero_img, command=lambda: click(0), hover_color="#0984e3", normal_color=num_bg, thickness=2)
else:
    create_hover_button(root, 5, 0, text=format_dual_digit(0), command=lambda: click(0), hover_color="#0984e3", normal_color=num_bg, thickness=2)

create_hover_button(root, 5, 1, text=".", command=lambda: click("."), hover_color="#0984e3", normal_color=num_bg, thickness=2)

create_hover_button(root, 2, 3, text="÷", font=("Arial", 16, "bold"), normal_color=op_bg, hover_color="#0984e3", fg="white", command=lambda: click("÷"))
create_hover_button(root, 3, 3, text="×", font=("Arial", 16, "bold"), normal_color=op_bg, hover_color="#0984e3", fg="white", command=lambda: click("×"))
create_hover_button(root, 4, 3, text="-", font=("Arial", 16, "bold"), normal_color=op_bg, hover_color="#0984e3", fg="white", command=lambda: click("-"))
create_hover_button(root, 5, 2, text="+", font=("Arial", 16, "bold"), normal_color=op_bg, hover_color="#0984e3", fg="white", command=lambda: click("+"))
create_hover_button(root, 5, 3, text="=", font=("Arial", 16, "bold"), normal_color="#55efc4", hover_color="#00b894", fg="white", command=equal)

highlight_selected(0)

joystick = None
last_move_time = 0.0
last_scan_time = 0.0
MOVE_DELAY = 0.18
DEADZONE = 0.65

if HAS_PYGAME:
    try:
        pygame.init()
        pygame.joystick.init()
    except Exception:
        pass


def ensure_joystick():
    global joystick
    if not HAS_PYGAME or joystick is not None:
        return
    try:
        pygame.joystick.quit()
        pygame.joystick.init()
        if pygame.joystick.get_count() > 0:
            joystick = pygame.joystick.Joystick(0)
            joystick.init()
            print("Connected controller:", joystick.get_name(), "Axes:", joystick.get_numaxes())
    except Exception:
        joystick = None


def poll_ps4_controller():
    global last_move_time, last_scan_time
    if HAS_PYGAME:
        try:
            pygame.event.pump()
            now = time.monotonic()

            if joystick is None and now - last_scan_time >= 1.0:
                last_scan_time = now
                ensure_joystick()

            if joystick is not None and now - last_move_time >= MOVE_DELAY:
                num_axes = joystick.get_numaxes()
                ax_x = joystick.get_axis(0) if num_axes > 0 else 0.0
                ax_y = joystick.get_axis(1) if num_axes > 1 else 0.0

                moved = False
                if abs(ax_x) > abs(ax_y):
                    if ax_x > DEADZONE:
                        move_selection(1, 0)
                        moved = True
                    elif ax_x < -DEADZONE:
                        move_selection(-1, 0)
                        moved = True
                else:
                    if ly := (ax_y if num_axes > 1 else 0.0):
                        if ly > DEADZONE:
                            move_selection(0, 1)
                            moved = True
                        elif ly < -DEADZONE:
                            move_selection(0, -1)
                            moved = True

                if not moved and joystick.get_numhats() > 0:
                    hx, hy = joystick.get_hat(0)
                    if hx != 0 or hy != 0:
                        move_selection(hx, -hy)
                        moved = True

                if moved:
                    last_move_time = now

            if joystick is not None:
                for event in pygame.event.get():
                    if event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1):
                        if nav_items:
                            cur_btn, _, _, _, _, _ = nav_items[selected_idx]
                            cur_btn.invoke()
        except Exception as err:
            print("Controller error:", err)

    root.after(40, poll_ps4_controller)


def on_close():
    if HAS_PYGAME:
        try:
            pygame.quit()
        except Exception:
            pass
    root.destroy()


root.protocol("WM_DELETE_WINDOW", on_close)
poll_ps4_controller()

root.mainloop()