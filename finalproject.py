import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import FreeSimpleGUI as sg
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Sources that were used:
# https://docs.pysimplegui.com/en/latest/cookbook/ecookbook/matplotlib/matplotlib-simple-plot/
# https://www.tutorialspoint.com/pysimplegui/pysimplegui_matplotlib_integration.htm
# https://www.electronics-tutorials.ws/accircuits/series-circuit.html
# https://numpy.org/doc/stable/
# https://realpython.com/pysimplegui-python/
# https://resources.pcb.cadence.com/blog/2020-steady-state-vs-transient-state-in-system-design-and-stability-analysis\
# I used the Applied Numerical Methods with Python for Engineers and Scientists textbook to help with implementing 
# eulode and learning about eulers method. I used pysimplegui documentation and a tutorials point article to help figure out how to get 
# the plot into the gui. For checking to make sure I had the right formulas I used an article from electronics tutorials. I used numpy 
# documentation for help when I was using numpy. I used Real python to learn and how to build the GUI. It helped with layouts, windows 
# and events. I used FreeSimpleGUI instead of PySimpleGUi since PySimpleGUI is no longer free, but FreeSimpleGUI 
# has the same documentation. I used GitHub Copilot Chat extension in vs code for debugging. I had a few missing braces and spelling issues 
# that it helped me with. I used the cadence article to justify using 0.70 for steady state. Steady-state occurs at the end
# of the response after transient, so only using the last 30% for getting impedance.

def resonant_frequency(L, C):
    return (1 / (2.0 * np.pi * np.sqrt(L * C)))

def eulode(tspan, y0, h, R, L, C, omega):
    ti = tspan[0]
    tf = tspan[1]
    if not (tf > ti + h):
        return
    t = []
    t.append(ti)
    nsteps = int((tf-ti)/h)
    for i in range(nsteps):
        t.append(ti+(i+1)*h)
    n = len(t)
    if t[n-1] < tf:
        t.append(tf)
        n = n+1
    y = np.zeros((n, 2))
    y[0] = y0
    for i in range(n-1):
        I_L = y[i, 0]
        V_C = y[i, 1]
        voltage_source = np.sin(omega * t[i])
        didt = (voltage_source - (R * I_L) - V_C) / L
        dvcdt = I_L / C
        dydt = np.array([didt, dvcdt])
        y[i+1] = y[i] + dydt * (t[i+1]-t[i])
    return t, y

def eulode_impedance(t, y, omega):
    time_array     = np.array(t)
    I_current = y[:, 0]
    V_source  = np.sin(omega * time_array)
    steadystate       = int(len(I_current) * 0.70) 
    V_amp     = np.max(np.abs(V_source[steadystate:]))
    I_amp     = np.max(np.abs(I_current[steadystate:]))
    return V_amp / I_amp

def validate(R_str, L_str, C_str):
    R, L, C = float(R_str), float(L_str), float(C_str)
    if R < 0:
        raise ValueError("Resistance must be greater than or equal to 0")
    if L <= 0:
        raise ValueError("Inductance must be greater than 0")
    if C <= 0: 
        raise ValueError("Capacitance must be greater than 0")
    return R, L, C

def help_formatting(val):
    if val >= 1e6:
        return f"{val/1e6:.5g} M"
    if val >= 1e3:
        return f"{val/1e3:.5g} k"
    return f"{val:.5g}"

def draw_figure(canvas, figure):
    figure_canvas_agg = FigureCanvasTkAgg(figure, canvas.TKCanvas)
    figure_canvas_agg.draw()
    figure_canvas_agg.get_tk_widget().pack(side="top", fill="both", expand=True)
    return figure_canvas_agg

def make_impedance_figure(R, L, C, f0):
    freqs  = np.linspace(f0 * 0.1, f0 * 10, 100)
    Z_vals = []

    for f in freqs:
        omega = 2 * np.pi * f
        t_end = 10.0 / f
        h     = 1.0 / (f * 5000)
        t, y  = eulode([0, t_end], [0, 0], h, R, L, C, omega)
        Z_vals.append(eulode_impedance(t, y, omega))

    fig, ax = plt.subplots(figsize=(8, 5), dpi=120)
    ax.plot(freqs, Z_vals, color="red", linewidth=1.5)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Impedance (Ohms)")
    ax.set_title("Impedance vs. Frequency")
    ax.legend()
    ax.grid(True, alpha=0.5)
    fig.tight_layout()
    return fig


sg.theme("DarkBlue3")
FONT        = ("Courier New", 14)
FONT_TITLE  = ("Courier New", 24, "bold")
FONT_SUB    = ("Courier New", 16)
FONT_INPUT  = ("Courier New", 18)
FONT_BUTTON = ("Courier New", 14, "bold")
FONT_RESULT = ("Courier New", 20, "bold")

def start_window():
    home_layout = [
        [sg.VPush()],
        [sg.Push(), sg.Text("RLC Circuit Calculator", font=FONT_TITLE, text_color="SteelBlue1"), sg.Push()],
        [sg.VPush()],
        [sg.Push(),
         sg.Button("▶ Play", key="play", font=FONT_BUTTON, size=(14, 2), button_color=("white", "SteelBlue3")),
         sg.Button("✕ Quit", key="quit", font=FONT_BUTTON, size=(14, 2), button_color=("white", "brown3")),
         sg.Push()],
        [sg.VPush()],
    ]
    return sg.Window("RLC circuit Calculator", home_layout, size=(650, 320), finalize=True)

def main_window():
    PANEL = "#34475a"
    VALUE_GREEN = "#68fc88"

    left_column = [
        [sg.Text("INPUT", font=FONT_RESULT, text_color="SteelBlue1", background_color=PANEL)],
        [sg.Text("Enter Circuit Values", font=FONT, text_color="lightgray", background_color=PANEL)],
        [sg.HorizontalSeparator(pad=((0, 0), (10, 18)))],

        [sg.Text("Resistance R (Ohms):", font=FONT_SUB, background_color=PANEL, pad=((5, 0), (0, 6)))],
        [sg.Input(key="-R-", font=FONT_INPUT, size=(29, 1), background_color="gray15", text_color="white", pad=((15, 18), (0, 18)), border_width=1)],

        [sg.Text("Inductance L (Henrys):", font=FONT_SUB, background_color=PANEL, pad=((5, 0), (0, 6)))],
        [sg.Input(key="-L-", font=FONT_INPUT, size=(29, 1), background_color="gray15", text_color="white",pad=((15, 18), (0, 18)), border_width=1)],

        [sg.Text("Capacitance C (Farads):", font=FONT_SUB, background_color=PANEL, pad=((5, 0), (0, 6)))],
        [sg.Input(key="-C-", font=FONT_INPUT, size=(29, 1), background_color="gray15", text_color="white",pad=((15, 18), (0, 18)), border_width=1)],

        [sg.HorizontalSeparator(pad=((0, 0), (2, 14)))],

        [sg.Button("Calculate", key="-CALCULATE-", font=FONT_BUTTON, size=(10, 2), button_color=("white", "SteelBlue3"),  pad=((15, 8), (0, 8))),
         sg.Button("Clear", key="-CLEAR-", font=FONT_BUTTON, size=(10, 2), button_color=("white", "gray40"), pad=((0, 18), (0, 8)))],
        
        [sg.Button("View Graph", key="-GRAPH-", font=FONT_BUTTON, size=(10, 2), button_color=("white", "goldenrod3"), pad=((15, 8), (0, 0))),
         sg.Button("Quit", key="-QUIT-", font=FONT_BUTTON, size=(10, 2), button_color=("white", "brown3"), pad=((0, 18), (0, 0)))],
    ]

    right_column = [
        [sg.Text("RESULTS", font=FONT_RESULT, text_color="SteelBlue1", background_color=PANEL)],
        [sg.Text("Computed Results", font=FONT, text_color="lightgray", background_color=PANEL)],
        [sg.HorizontalSeparator(pad=((0, 0), (10, 24)))],

        [sg.Text("Resonant Frequency f0:", font=FONT_SUB, size=(28, 1), background_color=PANEL),
         sg.Text("--", key="-F0-", font=FONT_RESULT, text_color=VALUE_GREEN, background_color=PANEL, size=(12, 1))],
        [sg.Text("", background_color=PANEL, pad=((0, 0), (0, 18)))],

        [sg.Text("Impedance at f0:", font=FONT_SUB, size=(28, 1), background_color=PANEL),
         sg.Text("--", key="-Z0-", font=FONT_RESULT, text_color=VALUE_GREEN, background_color=PANEL, size=(12, 1))],
        [sg.Text("", background_color=PANEL, pad=((0, 0), (0, 18)))],
    ]

    layout = [
        [sg.Push(),
         sg.Text("RLC Circuit Calculator", font=("Courier New", 30, "bold"), text_color="SteelBlue1"),
         sg.Push()],
        [sg.HorizontalSeparator(pad=((12, 12), (12, 14)))],
        [sg.Column(left_column, size=(430, 580), vertical_alignment="top", background_color=PANEL, pad=((30, 10), (18, 18))),
         sg.VSeperator(),
         sg.Column(right_column, size=(650, 580), vertical_alignment="top", background_color=PANEL, pad=((10, 30), (18, 18)))]
    ]

    return sg.Window("RLC Circuit Calculator", layout, size=(1180, 700), finalize=True)

def graph_window(fig):
    layout = [
        [sg.VPush()], 
        [sg.Push(), sg.Canvas(key="-CANVAS-"), sg.Push()],
        [sg.VPush()],
        [sg.Push(),
         sg.Button("← Back", key="-BACK-", font=FONT_BUTTON, size=(10, 1)),
         sg.Push()],
        [sg.Sizer(0, 50)] 
    ]

    window = sg.Window("RLC Circuit Calculator", layout, size=(1180, 880), finalize=True)
    draw_figure(window["-CANVAS-"], fig)
    return window

def main():
    start = start_window()

    while True:
        event, values = start.read()

        if event in (sg.WIN_CLOSED, "quit"):
            start.close()
            return
        
        if event == "play":
            start.close()
            break

    window = main_window()
    graph_data = None

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, "-QUIT-"):
            break

        if event == "-CALCULATE-":
            try:
                R, L, C = validate(values["-R-"], values["-L-"], values["-C-"])
                window.refresh()

                f0      = resonant_frequency(L, C)
                omega0  = 2 * np.pi * f0
                t_end   = 10.0 / f0
                h       = 1.0 / (f0 * 5000)
                t, y    = eulode([0, t_end], [0, 0], h, R, L, C, omega0)
                Z0      = eulode_impedance(t, y, omega0)

                window["-F0-"].update(f"{help_formatting(f0)} Hz")
                window["-Z0-"].update(f"{help_formatting(Z0)} Ohms")

                graph_data = (R,L,C,f0)

            except Exception as e:
                print(e)

        elif event == "-CLEAR-":
            window["-R-"].update("")
            window["-L-"].update("")
            window["-C-"].update("")
            window["-F0-"].update("--")
            window["-Z0-"].update("--")
            graph_data = None

        elif event == "-GRAPH-":
            if graph_data is None:
                continue

            fig = make_impedance_figure(*graph_data)
            gwin = graph_window(fig)

            while True:
                g_res = gwin.read()
                gevent = g_res[0] if g_res else sg.WIN_CLOSED

                if gevent in (sg.WIN_CLOSED, "-BACK-"):
                    gwin.close()
                    plt.close(fig)
                    window.bring_to_front()
                    window.refresh()
                    break

    window.close()

if __name__ == "__main__":
    main()


