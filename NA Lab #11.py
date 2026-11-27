"""
Numerical Analysis - Lab 11: Composite Trapezoidal Rule (GUI)

Tab 1  Task 1  - reusable routine, tested on a known integral
Tab 2  Task 2  - comparison with SciPy's quad for several n
Tab 3  Task 3  - river pollutant load from the hourly data set

Requires: Python 3, tkinter, matplotlib, scipy
"""
import math
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from scipy.integrate import quad

def composite_trapezoidal(f, a, b, n):
    if n < 1 or int(n) != n:
        raise ValueError('n must be a positive integer')
    n = int(n)
    h = (b - a) / n
    ys = [f(a + i * h) for i in range(n + 1)]
    bracket = ys[0] + ys[-1] + 2 * sum(ys[1:-1])
    return (h / 2 * bracket, h, bracket, ys)

def trapezoidal_from_data(y, h):
    bracket = y[0] + y[-1] + 2 * sum(y[1:-1])
    return (h / 2 * bracket, bracket)
_SAFE = {k: getattr(math, k) for k in dir(math) if not k.startswith('_')}
_SAFE.update({'abs': abs, 'ln': math.log})

def make_function(expr):
    expr = expr.strip().replace('^', '**')
    if not expr:
        raise ValueError('Enter an integrand f(x)')
    code = compile(expr, '<integrand>', 'eval')

    def f(x):
        return eval(code, {'__builtins__': {}}, {**_SAFE, 'x': x})
    f(1.0)
    return f

def parse_number(text):
    return float(eval(text.strip().replace('^', '**'), {'__builtins__': {}}, dict(_SAFE)))
GREEN = '#3dff6b'
DARK = '#0e8f2e'
PALE = '#eafff0'
INK = '#062a12'
TIME = list(range(25))
CONC = [12, 14, 15, 17, 20, 23, 27, 30, 32, 31, 29, 26, 24, 22, 21, 23, 25, 28, 30, 29, 26, 22, 18, 15, 14]

class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title('Lab 11 - Composite Trapezoidal Rule')
        self.geometry('1000x720')
        self.apply_theme()
        nb = ttk.Notebook(self)
        nb.pack(fill='both', expand=True, padx=6, pady=6)
        self.t1 = ttk.Frame(nb)
        self.t2 = ttk.Frame(nb)
        self.t3 = ttk.Frame(nb)
        nb.add(self.t1, text='Task 1 - The routine')
        nb.add(self.t2, text='Task 2 - Comparison')
        nb.add(self.t3, text='Task 3 - Pollutant load')
        self.build_task1()
        self.build_task2()
        self.build_task3()
        for box in (self.out1, self.out2, self.out3):
            box.config(bg=PALE)

    def apply_theme(self):
        st = ttk.Style(self)
        st.theme_use('clam')
        self.configure(bg=GREEN)
        st.configure('.', background=GREEN, foreground=INK, fieldbackground='white')
        st.configure('TNotebook', background=GREEN)
        st.configure('TNotebook.Tab', background=DARK, foreground='white', padding=(14, 6))
        st.map('TNotebook.Tab', background=[('selected', GREEN)], foreground=[('selected', INK)])
        st.configure('TLabelframe', background=GREEN)
        st.configure('TLabelframe.Label', background=GREEN, foreground=INK)
        st.configure('TButton', background=DARK, foreground='white', padding=6)
        st.map('TButton', background=[('active', '#17a83a')])
        st.configure('Treeview', background='white', fieldbackground='white')
        st.configure('Treeview.Heading', background=DARK, foreground='white')

    def inputs(self, parent, with_n=True, n_label='n (subintervals)', n_default='4', exact=True):
        fr = ttk.LabelFrame(parent, text='Input')
        fr.pack(fill='x', padx=8, pady=8)
        v = {}
        rows = [('f(x) =', 'f', 'x**2'), ('a =', 'a', '0'), ('b =', 'b', '2')]
        if with_n:
            rows.append((n_label, 'n', n_default))
        if exact:
            rows.append(('Exact value (optional)', 'exact', '8/3'))
        for r, (lab, key, dflt) in enumerate(rows):
            ttk.Label(fr, text=lab).grid(row=r, column=0, sticky='w', padx=6, pady=3)
            v[key] = tk.StringVar(value=dflt)
            ttk.Entry(fr, textvariable=v[key], width=34).grid(row=r, column=1, sticky='w', padx=6, pady=3)
        ttk.Label(fr, text='Use ** or ^ for powers; sin, cos, exp, sqrt, log, pi, e are available.', foreground='gray').grid(row=len(rows), column=0, columnspan=2, sticky='w', padx=6)
        return v

    @staticmethod
    def write(widget, text):
        widget.config(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('1.0', text)
        widget.config(state='disabled')

    def build_task1(self):
        self.v1 = self.inputs(self.t1)
        bf = ttk.Frame(self.t1)
        bf.pack(fill='x', padx=8)
        ttk.Button(bf, text='Compute', command=self.run1).pack(side='left')
        ttk.Button(bf, text='Run built-in test  (x^2 on [0,2], n=4)', command=self.test1).pack(side='left', padx=8)
        self.out1 = tk.Text(self.t1, height=18, font=('Consolas', 11), state='disabled')
        self.out1.pack(fill='both', expand=True, padx=8, pady=8)

    def run1(self, vars_=None):
        v = vars_ or self.v1
        try:
            f = make_function(v['f'].get())
            a, b = (parse_number(v['a'].get()), parse_number(v['b'].get()))
            n = int(v['n'].get())
            I, h, br, ys = composite_trapezoidal(f, a, b, n)
        except Exception as ex:
            messagebox.showerror('Input error', str(ex))
            return
        lines = [f"Integrand        f(x) = {v['f'].get()}", f'Interval         [{a}, {b}]', f'Strips           n = {n}', f'Strip width      h = (b-a)/n = {h:.6f}', f'Ordinates        f0 = {ys[0]:.6f},  fn = {ys[-1]:.6f}', f'Weighted bracket (f0+fn) + 2*sum(f1..f{n - 1}) = {br:.6f}', f'Trapezoidal I_T  = (h/2)*bracket = {I:.8f}']
        ex = v['exact'].get().strip() if 'exact' in v else ''
        if ex:
            try:
                e = parse_number(ex)
                lines += [f'Exact value      = {e:.8f}', f'Absolute error   = {abs(I - e):.3e}', f'Relative error   = {abs(I - e) / abs(e) * 100:.4f} %']
            except Exception:
                lines.append('(exact value could not be read)')
        self.write(self.out1, '\n'.join(lines))

    def test1(self):
        for k, val in zip(('f', 'a', 'b', 'n', 'exact'), ('x**2', '0', '2', '4', '8/3')):
            self.v1[k].set(val)
        self.run1()
        f = lambda x: 3 * x + 1
        I, *_ = composite_trapezoidal(f, 0, 4, 5)
        txt = self.out1.get('1.0', 'end').rstrip()
        txt += f'\n\nSanity check - straight line 3x+1 on [0,4], n=5:\n  I_T = {I:.6f}, exact = 28.000000  (rule is exact for straight lines)\nx^2 is concave up, so the chords lie above the curve and the rule overestimates (2.75 > 2.6667).'
        self.write(self.out1, txt)

    def build_task2(self):
        self.v2 = self.inputs(self.t2, n_label='n values (comma-separated)', n_default='4, 8, 16, 32', exact=False)
        ttk.Button(self.t2, text='Compare with scipy.integrate.quad', command=self.run2).pack(anchor='w', padx=8)
        cols = ('n', 'h', 'Trapezoidal', 'Library (quad)', 'Abs. diff', '% diff')
        self.tree2 = ttk.Treeview(self.t2, columns=cols, show='headings', height=7)
        for c in cols:
            self.tree2.heading(c, text=c)
            self.tree2.column(c, width=140, anchor='center')
        self.tree2.pack(fill='x', padx=8, pady=8)
        self.out2 = tk.Text(self.t2, height=12, wrap='word', font=('Segoe UI', 10), state='disabled')
        self.out2.pack(fill='both', expand=True, padx=8, pady=(0, 8))

    def run2(self):
        v = self.v2
        try:
            f = make_function(v['f'].get())
            a, b = (parse_number(v['a'].get()), parse_number(v['b'].get()))
            ns = [int(s) for s in v['n'].get().split(',') if s.strip()]
            if len(ns) < 2:
                raise ValueError('Give at least two values of n')
            lib, err = quad(f, a, b)
        except Exception as ex:
            messagebox.showerror('Input error', str(ex))
            return
        self.tree2.delete(*self.tree2.get_children())
        diffs = []
        for n in ns:
            I, h, _, _ = composite_trapezoidal(f, a, b, n)
            d = abs(I - lib)
            pct = d / abs(lib) * 100 if lib != 0 else float('nan')
            diffs.append(d)
            self.tree2.insert('', 'end', values=(n, f'{h:.5f}', f'{I:.8f}', f'{lib:.8f}', f'{d:.3e}', f'{pct:.5f} %'))
        note = f'Library value (scipy.integrate.quad) = {lib:.10f}, estimated quad error = {err:.1e}\n\nREFERENCE: I regard quad as the reference.\nWhy: quad is adaptive (QUADPACK, Gauss-Kronrod). It chooses its own sub-intervals until an error tolerance is met and reports an error estimate, so it is accurate to near machine precision for smooth integrands. The trapezoidal result depends on the n chosen and carries a truncation error that falls only as h^2.\n'
        if len(diffs) >= 2 and diffs[-1] > 0 and (diffs[-2] > 0):
            ratio = diffs[-2] / diffs[-1]
            note += f'\nObserved behaviour: going from n={ns[-2]} to n={ns[-1]} the difference shrinks by a factor of {ratio:.2f}; doubling n should give about 4 (error proportional to h^2).\n'
        note += '\nCaveat: quad is itself an approximation, so it is the reference only in the practical sense. Where an exact analytical value is known (Task 1) that is the true reference.'
        self.write(self.out2, note)

    def build_task3(self):
        top = ttk.Frame(self.t3)
        top.pack(fill='both', expand=True)
        left = ttk.Frame(top)
        left.pack(side='left', fill='y', padx=8, pady=8)
        tv = ttk.Treeview(left, columns=('t', 'c'), show='headings', height=18)
        tv.heading('t', text='Time (h)')
        tv.heading('c', text='Conc. (mg/L)')
        tv.column('t', width=70, anchor='center')
        tv.column('c', width=100, anchor='center')
        for t, c in zip(TIME, CONC):
            tv.insert('', 'end', values=(t, c))
        tv.pack(side='left', fill='y')
        sb = ttk.Scrollbar(left, command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side='left', fill='y')
        ttk.Button(left, text='Compute load', command=self.run3).pack(pady=6)
        right = ttk.Frame(top)
        right.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        self.fig = Figure(figsize=(6, 3.6), dpi=100, facecolor=GREEN)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        self.out3 = tk.Text(self.t3, height=14, wrap='word', font=('Segoe UI', 10), state='disabled')
        self.out3.pack(fill='x', padx=8, pady=(0, 8))
        self.run3()

    def run3(self):
        h = TIME[1] - TIME[0]
        n = len(CONC) - 1
        load, br = trapezoidal_from_data(CONC, h)
        strips = [(CONC[i] + CONC[i + 1]) / 2 * h for i in range(n)]
        order = sorted(range(n), key=lambda i: -strips[i])
        top4 = sorted(order[:4])
        top_sum = sum((strips[i] for i in top4))
        peak1 = max(range(0, 13), key=lambda i: CONC[i])
        peak2 = max(range(13, 25), key=lambda i: CONC[i])
        trough = min(range(peak1, peak2 + 1), key=lambda i: CONC[i])
        mean = load / (TIME[-1] - TIME[0])
        ax = self.ax
        ax.clear()
        ax.set_facecolor(PALE)
        ax.plot(TIME, CONC, 'o-', color='#0b6b22')
        ax.fill_between(TIME, CONC, alpha=0.25, color='#0b6b22')
        for i in top4:
            ax.axvspan(i, i + 1, color='orange', alpha=0.35)
        ax.axhline(mean, ls='--', color='gray', lw=1)
        ax.set_xlabel('Time (h)')
        ax.set_ylabel('Concentration (mg/L)')
        ax.set_title('Pollutant concentration vs time')
        ax.set_xticks(range(0, 25, 2))
        ax.grid(True, alpha=0.4)
        self.fig.tight_layout()
        self.canvas.draw()
        txt = f'Number of strips n = {n},  h = {h} hour\nWeighted bracket = (f0+fn) + 2*sum(f1..f{n - 1}) = {br:g}\nTOTAL POLLUTANT LOAD = (h/2)*bracket = {load:g} mg*h/L\nMean concentration over the day = {mean:.2f} mg/L\n\nCOMMENT\nThe integral is the area under the concentration curve, so its size is (average concentration) x (24 h): about {mean:.1f} mg/L x 24 h = {load:g} mg*h/L. The curve has two humps: a morning peak of {CONC[peak1]} mg/L at t = {peak1} h and an evening peak of {CONC[peak2]} mg/L at t = {peak2} h, separated by a trough of {CONC[trough]} mg/L at t = {trough} h. The concentration is lowest at the start and end of the day ({CONC[0]} and {CONC[-1]} mg/L).\nThe hours that contribute most are those around the peaks: the four largest strips are ' + ', '.join((f'{i}-{i + 1} h' for i in top4)) + f', which together give {top_sum:g} mg*h/L = {top_sum / load * 100:.1f}% of the total from only {4 / n * 100:.1f}% of the day (shaded orange). Near the peaks the curve is concave down, so the chords lie below it and the trapezoidal rule slightly underestimates there; in the trough it is concave up and slightly overestimates.\nUNITS NOTE: mg*h/L is concentration x time. To get an actual mass of pollutant (mg or kg) you would multiply by the river discharge Q(t), e.g. m^3/s, which is not given here.'
        self.write(self.out3, txt)
if __name__ == '__main__':
    App().mainloop()