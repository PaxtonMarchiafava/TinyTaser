

import tkinter as tk

def select_screen_region():
    """
    Opens a full-screen overlay. Click and drag to draw a rectangle
    over the area you want to monitor (e.g. a health bar).
    Press ESC to cancel.

    Returns:
        tuple: (left, top, width, height) or None if cancelled
    """
    coords = {}

    root = tk.Tk()
    root.attributes("-fullscreen", True)
    root.attributes("-alpha", 0.3) # semi-transparent so you can see the screen
    root.attributes("-topmost", True)
    root.configure(bg="black")
    root.config(cursor="cross")

    canvas = tk.Canvas(root, bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    rect_id = None
    start_x = start_y = 0

    def on_mouse_down(event):
        nonlocal start_x, start_y, rect_id
        start_x, start_y = event.x, event.y
        rect_id = canvas.create_rectangle(
            start_x, start_y, start_x, start_y,
            outline="red", width=2
        )

    def on_mouse_move(event):
        if rect_id is not None:
            canvas.coords(rect_id, start_x, start_y, event.x, event.y)

    def on_mouse_up(event):
        end_x, end_y = event.x, event.y
        left = min(start_x, end_x)
        top = min(start_y, end_y)
        width = abs(end_x - start_x)
        height = abs(end_y - start_y)
        coords["region"] = (left, top, width, height)
        root.destroy()

    def on_escape(event):
        coords["region"] = None
        root.destroy()

    canvas.bind("<ButtonPress-1>", on_mouse_down)
    canvas.bind("<B1-Motion>", on_mouse_move)
    canvas.bind("<ButtonRelease-1>", on_mouse_up)
    root.bind("<Escape>", on_escape)

    root.mainloop()
    return coords.get("region")

print(select_screen_region())

