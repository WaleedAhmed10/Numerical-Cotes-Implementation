import math
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


# ---------------- Numerical methods ----------------
def get_values(f, a, b, n):
    h = (b - a) / n
    x = [a + i * h for i in range(n + 1)]
    y = [f(xi) for xi in x]
    return h, x, y


# 1. Trapezoidal Rule
def trapezoidal(f, a, b, n):
    h, x, y = get_values(f, a, b, n)
    return (h / 2) * (y[0] + 2 * sum(y[1:-1]) + y[-1])


# 2. Simpson's 1/3 Rule
def simpson_13(f, a, b, n):
    if n % 2 != 0:
        raise ValueError("n must be even")
    h, x, y = get_values(f, a, b, n)
    return (h / 3) * (y[0] + y[-1] + 4 * sum(y[1:-1:2]) + 2 * sum(y[2:-1:2]))


# 3. Simpson's 3/8 Rule
def simpson_38(f, a, b, n):
    if n % 3 != 0:
        raise ValueError("n must be divisible by 3")
    h, x, y = get_values(f, a, b, n)
    area = 0
    for i in range(0, n, 3):
        area += (3 * h / 8) * (y[i] + 3*y[i+1] + 3*y[i+2] + y[i+3])
    return area


# 4. Weddle's Rule
def weddle(f, a, b, n):
    if n % 6 != 0:
        raise ValueError("n must be divisible by 6")
    h, x, y = get_values(f, a, b, n)
    area = 0
    for i in range(0, n, 6):
        area += (3 * h / 10) * (y[i] + 5*y[i+1] + y[i+2] + 6*y[i+3]
                                + y[i+4] + 5*y[i+5] + y[i+6])
    return area


# 5. Boole's Rule
def booles(f, a, b, n):
    if n % 4 != 0:
        raise ValueError("n must be divisible by 4")
    h, x, y = get_values(f, a, b, n)
    area = 0
    for i in range(0, n, 4):
        area += (2 * h / 45) * (7*y[i] + 32*y[i+1] + 12*y[i+2]
                                + 32*y[i+3] + 7*y[i+4])
    return area


METHODS = [
    ("Trapezoidal", trapezoidal),
    ("Simpson's 1/3", simpson_13),
    ("Simpson's 3/8", simpson_38),
    ("Weddle's", weddle),
    ("Boole's", booles),
]


FORMULAS = {
    "Trapezoidal": "h/2 [y0 + 2(y1 + ... + y(n-1)) + yn]",
    "Simpson's 1/3": "h/3 [y0 + 4(odd terms) + 2(even terms) + yn]",
    "Simpson's 3/8": "3h/8 [y0 + 3y1 + 3y2 + y3] per 3 intervals",
    "Weddle's": "3h/10 [y0 + 5y1 + y2 + 6y3 + y4 + 5y5 + y6] per 6 intervals",
    "Boole's": "2h/45 [7y0 + 32y1 + 12y2 + 32y3 + 7y4] per 4 intervals",
}


MATH_NAMES = {k: v for k, v in vars(math).items() if not k.startswith("_")}
MATH_NAMES.update({"math": math, "abs": abs})


def make_function(expression):
    code = compile(expression.replace("^", "**"), "<f(x)>", "eval")
    return lambda x: eval(code, {"__builtins__": {}}, {**MATH_NAMES, "x": x})


def parse_number(text):
    """Accepts numbers and expressions such as pi/2."""
    return float(eval(text, {"__builtins__": {}}, MATH_NAMES))


class IntegrationApp:
    def __init__(self, root):
        self.root = root
        root.title("Numerical Integration - Newton-Cotes Formulae")
        root.geometry("1100x700")

        # Inputs
        top = ttk.LabelFrame(root, text="Input", padding=10)
        top.pack(fill="x", padx=10, pady=5)

        self.entries = []
        fields = [("f(x):", "math.sin(x)", 28), ("a:", "0", 8),
                  ("b:", "pi", 8), ("n:", "12", 8)]
        for col, (label, default, width) in enumerate(fields):
            ttk.Label(top, text=label).grid(row=0, column=2 * col, padx=4)
            entry = ttk.Entry(top, width=width)
            entry.insert(0, default)
            entry.grid(row=0, column=2 * col + 1, padx=4)
            self.entries.append(entry)

        ttk.Button(top, text="Calculate", command=self.calculate).grid(row=0, column=8, padx=8)
        ttk.Button(top, text="Clear", command=self.clear).grid(row=0, column=9)

        info = ttk.Frame(root)
        info.pack(fill="x", padx=12)
        self.step_label = ttk.Label(info, text="Step Size (h): -", font=("Arial", 11, "bold"))
        self.step_label.pack(side="left")
        self.method_box = ttk.Combobox(info, values=[name for name, _ in METHODS],
                                       state="readonly", width=18)
        self.method_box.current(0)
        self.method_box.pack(side="right")
        ttk.Label(info, text="Show on graph:").pack(side="right", padx=5)
        self.method_box.bind("<<ComboboxSelected>>", lambda event: self.calculate())

        body = ttk.Frame(root)
        body.pack(fill="both", expand=True, padx=10, pady=5)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")
        right = ttk.LabelFrame(body, text="Area Under the Curve")
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))

        # Results table
        ttk.Label(left, text="Integration Results").pack(anchor="w")
        self.results = self.make_table(left, ("Method", "Area"), (150, 220), 5)
        self.results.pack(fill="x")

        # Function values table
        ttk.Label(left, text="Function Values").pack(anchor="w", pady=(10, 0))
        frame = ttk.Frame(left)
        frame.pack(fill="both", expand=True)
        self.values = self.make_table(frame, ("i", "x", "f(x)"), (60, 140, 150), 15)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.values.yview)
        self.values.configure(yscrollcommand=scroll.set)
        self.values.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Plot
        self.figure = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=right)
        NavigationToolbar2Tk(self.canvas, right)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        root.bind("<Return>", lambda event: self.calculate())

    def make_table(self, parent, columns, widths, height):
        table = ttk.Treeview(parent, columns=columns, show="headings", height=height)
        for name, width in zip(columns, widths):
            table.heading(name, text=name)
            table.column(name, width=width, anchor="center")
        return table

    def clear_output(self):
        for table in (self.results, self.values):
            table.delete(*table.get_children())
        self.step_label.config(text="Step Size (h): -")
        self.ax.clear()
        self.canvas.draw()

    def clear(self):
        for entry in self.entries:
            entry.delete(0, "end")
        self.clear_output()

    def calculate(self):
        try:
            expression, a_text, b_text, n_text = [e.get().strip() for e in self.entries]
            f = make_function(expression)
            a, b = parse_number(a_text), parse_number(b_text)
            n = int(n_text)
            if n <= 0 or b <= a:
                raise ValueError("n must be positive and b must be greater than a.")
            h, x, y = get_values(f, a, b, n)
            plot_x = [a + i * (b - a) / 500 for i in range(501)]
            plot_y = [f(v) for v in plot_x]
            if not all(math.isfinite(v) for v in y + plot_y):
                raise ValueError("f(x) is not finite on the interval.")

            results = []
            for name, method in METHODS:
                try:
                    results.append((name, f"{method(f, a, b, n):.10f}"))
                except ValueError as error:
                    results.append((name, f"N/A ({error})"))
        except Exception as error:
            self.clear_output()
            messagebox.showerror("Invalid input", str(error))
            return

        self.clear_output()
        self.step_label.config(text=f"Step Size (h): {h:.6f}")
        for row in results:
            self.results.insert("", "end", values=row)
        for i, (xi, yi) in enumerate(zip(x, y)):
            self.values.insert("", "end", values=(i, f"{xi:.6f}", f"{yi:.6f}"))

        self.ax.plot(plot_x, plot_y, label="f(x)")
        self.ax.fill_between(plot_x, plot_y, 0, alpha=0.3, label="Area under the curve")
        self.ax.plot(x, y, "o", color="red", markersize=4, label="Sample points")
        self.ax.axhline(0, color="black", linewidth=0.8)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        chosen = self.method_box.get()
        area = dict(results)[chosen]
        self.ax.set_title(f"Area using {chosen} Rule: {area}\n{FORMULAS[chosen]}",
                          fontsize=10)
        self.ax.legend()
        self.ax.grid(True)
        self.figure.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    window = tk.Tk()
    IntegrationApp(window)
    window.mainloop()