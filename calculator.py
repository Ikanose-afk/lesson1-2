"""有按鈕的計算機，用滑鼠點選即可計算。"""

import tkinter as tk
from tkinter import font as tkfont


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("計算機")
        self.resizable(False, False)
        self.configure(bg="#1c1c1e")

        self.stored = None
        self.operator = None
        self.reset_next = False

        self.display = tk.StringVar(value="0")
        self._build()
        self.bind("<Key>", self._on_key)
        self.focus_set()

    def _build(self):
        display_font = tkfont.Font(family="Segoe UI", size=28)
        button_font = tkfont.Font(family="Segoe UI", size=16)

        screen = tk.Label(
            self,
            textvariable=self.display,
            anchor="e",
            bg="#1c1c1e",
            fg="white",
            font=display_font,
            padx=16,
            pady=24,
        )
        screen.grid(row=0, column=0, columnspan=4, sticky="ew")

        buttons = [
            ("C", 1, 0, self.clear, "#636366"),
            ("⌫", 1, 1, self.backspace, "#636366"),
            ("%", 1, 2, self.percent, "#636366"),
            ("÷", 1, 3, lambda: self.set_operator("/"), "#ff9f0a"),
            ("7", 2, 0, lambda: self.input_digit("7"), "#2c2c2e"),
            ("8", 2, 1, lambda: self.input_digit("8"), "#2c2c2e"),
            ("9", 2, 2, lambda: self.input_digit("9"), "#2c2c2e"),
            ("×", 2, 3, lambda: self.set_operator("*"), "#ff9f0a"),
            ("4", 3, 0, lambda: self.input_digit("4"), "#2c2c2e"),
            ("5", 3, 1, lambda: self.input_digit("5"), "#2c2c2e"),
            ("6", 3, 2, lambda: self.input_digit("6"), "#2c2c2e"),
            ("−", 3, 3, lambda: self.set_operator("-"), "#ff9f0a"),
            ("1", 4, 0, lambda: self.input_digit("1"), "#2c2c2e"),
            ("2", 4, 1, lambda: self.input_digit("2"), "#2c2c2e"),
            ("3", 4, 2, lambda: self.input_digit("3"), "#2c2c2e"),
            ("+", 4, 3, lambda: self.set_operator("+"), "#ff9f0a"),
            ("±", 5, 0, self.toggle_sign, "#2c2c2e"),
            ("0", 5, 1, lambda: self.input_digit("0"), "#2c2c2e"),
            (".", 5, 2, self.input_dot, "#2c2c2e"),
            ("=", 5, 3, self.equals, "#ff9f0a"),
        ]

        for text, row, column, command, color in buttons:
            button = tk.Button(
                self,
                text=text,
                command=command,
                font=button_font,
                bg=color,
                fg="white",
                activebackground="#3a3a3c" if color == "#2c2c2e" else color,
                activeforeground="white",
                relief="flat",
                bd=0,
                width=4,
                height=2,
            )
            button.grid(row=row, column=column, padx=4, pady=4, sticky="nsew")

    def input_digit(self, digit):
        current = self.display.get()
        if self.reset_next or current == "錯誤":
            self.display.set(digit)
            self.reset_next = False
            return
        if current == "0":
            self.display.set(digit)
            return
        if current == "-0":
            self.display.set("-" + digit)
            return
        if len(current.replace("-", "").replace(".", "")) >= 12:
            return
        self.display.set(current + digit)

    def input_dot(self):
        current = self.display.get()
        if self.reset_next or current == "錯誤":
            self.display.set("0.")
            self.reset_next = False
            return
        if "." not in current:
            self.display.set(current + ".")

    def set_operator(self, operator):
        if self.display.get() == "錯誤":
            return
        if self.operator is not None and not self.reset_next:
            self.equals()
            if self.display.get() == "錯誤":
                return
        self.stored = self._current_number()
        self.operator = operator
        self.reset_next = True

    def equals(self):
        if self.operator is None or self.stored is None or self.display.get() == "錯誤":
            return
        right = self._current_number()
        try:
            result = self._apply(self.stored, self.operator, right)
        except ZeroDivisionError:
            self.display.set("錯誤")
            self.stored = None
            self.operator = None
            self.reset_next = True
            return
        self.display.set(self._format(result))
        self.stored = None
        self.operator = None
        self.reset_next = True

    def clear(self):
        self.display.set("0")
        self.stored = None
        self.operator = None
        self.reset_next = False

    def backspace(self):
        if self.reset_next or self.display.get() == "錯誤":
            self.display.set("0")
            self.reset_next = False
            return
        current = self.display.get()[:-1]
        if current in ("", "-"):
            current = "0"
        self.display.set(current)

    def percent(self):
        if self.display.get() == "錯誤":
            return
        self.display.set(self._format(self._current_number() / 100))
        self.reset_next = True

    def toggle_sign(self):
        current = self.display.get()
        if current == "錯誤":
            return
        if current.startswith("-"):
            self.display.set(current[1:])
        elif current != "0":
            self.display.set("-" + current)

    def _current_number(self):
        text = self.display.get()
        if text in ("", ".", "-"):
            return 0.0
        return float(text)

    @staticmethod
    def _apply(left, operator, right):
        if operator == "+":
            return left + right
        if operator == "-":
            return left - right
        if operator == "*":
            return left * right
        if operator == "/":
            if right == 0:
                raise ZeroDivisionError
            return left / right
        raise ValueError(operator)

    @staticmethod
    def _format(number):
        if number == int(number) and abs(number) < 1e12:
            return str(int(number))
        text = f"{number:.10g}"
        return text

    def _on_key(self, event):
        if event.char.isdigit():
            self.input_digit(event.char)
        elif event.char == ".":
            self.input_dot()
        elif event.char in "+-*/":
            self.set_operator(event.char)
        elif event.keysym in ("Return", "KP_Enter", "equal"):
            self.equals()
        elif event.keysym == "BackSpace":
            self.backspace()
        elif event.keysym == "Escape":
            self.clear()


if __name__ == "__main__":
    Calculator().mainloop()
