from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from moneyconvert.config.settings import APP_NAME, AUTO_REFRESH_MS, PERIOD_DAYS
from moneyconvert.services.currencies import CurrencyCatalog
from moneyconvert.services.converter import CurrencyConverter
from moneyconvert.services.exchange_api import ExchangeAPIError, ExchangeRateClient
from moneyconvert.services.models import ChartStats, ConversionResult
from moneyconvert.services.validation import ValidationError
from moneyconvert.storage.history import ConversionHistory
from moneyconvert.utils.paths import resource_path


THEME = {
    "window": "#111317",
    "select_active": "#263734",
    "panel": "#1d2026",
    "panel_border": "#343942",
    "panel_soft": "#242832",
    "text": "#f5f5f7",
    "muted": "#a6abb5",
    "faint": "#6f7683",
    "accent": "#5bd6c7",
    "accent_dark": "#1d8f86",
    "coral": "#ff7a68",
    "input": "#15181d",
    "line": "#333844",
}


def rounded_rectangle(canvas: tk.Canvas, x1: int, y1: int, x2: int, y2: int, radius: int, **kwargs) -> int:
    # desenha os contornos arredondados usados na interface
    points = [
        x1 + radius,
        y1,
        x2 - radius,
        y1,
        x2,
        y1,
        x2,
        y1 + radius,
        x2,
        y2 - radius,
        x2,
        y2,
        x2 - radius,
        y2,
        x1 + radius,
        y2,
        x1,
        y2,
        x1,
        y2 - radius,
        x1,
        y1 + radius,
        x1,
        y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=18, **kwargs)


class GlassPanel(tk.Canvas):
    # cria os painéis principais com fundo e bordas arredondadas
    def __init__(self, parent: tk.Misc, padding: int = 20) -> None:
        super().__init__(parent, bg=THEME["window"], highlightthickness=0, bd=0)
        self.padding = padding
        self.body = tk.Frame(self, bg=THEME["panel"])
        self._window_id = self.create_window(padding, padding, window=self.body, anchor="nw")
        self.bind("<Configure>", self._redraw)

    def _redraw(self, _event: tk.Event | None = None) -> None:
        self.delete("panel_shape")
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 4 or height < 4:
            return
        rounded_rectangle(
            self,
            1,
            1,
            width - 1,
            height - 1,
            22,
            fill=THEME["panel"],
            outline=THEME["panel_border"],
            width=1,
            tags="panel_shape",
        )
        self.tag_lower("panel_shape")
        self.coords(self._window_id, self.padding, self.padding)
        self.itemconfigure(self._window_id, width=max(width - self.padding * 2, 1), height=max(height - self.padding * 2, 1))


class RoundedButton(tk.Canvas):
    # cria um botão visual personalizado sobre o canvas
    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command,
        fill: str,
        active_fill: str,
        foreground: str = THEME["text"],
        width: int = 128,
    ) -> None:
        super().__init__(parent, width=width, height=42, bg=THEME["panel"], highlightthickness=0, bd=0, cursor="pointinghand")
        self.text = text
        self.command = command
        self.fill = fill
        self.active_fill = active_fill
        self.foreground = foreground
        self._draw(fill)
        self.bind("<Enter>", lambda _event: self._draw(self.active_fill))
        self.bind("<Leave>", lambda _event: self._draw(self.fill))
        self.bind("<Button-1>", lambda _event: self.command())

    def _draw(self, fill: str) -> None:
        self.delete("all")
        rounded_rectangle(self, 1, 1, int(self["width"]) - 1, 41, 14, fill=fill, outline="")
        self.create_text(
            int(self["width"]) / 2,
            21,
            text=self.text,
            fill=self.foreground,
            font=("SF Pro Text", 13, "bold"),
        )


class RoundedEntry(tk.Canvas):
    # envolve o campo de texto com o estilo visual do aplicativo
    def __init__(self, parent: tk.Misc, textvariable: tk.StringVar, width: int = 180, readonly: bool = False) -> None:
        super().__init__(parent, width=width, height=46, bg=THEME["panel"], highlightthickness=0, bd=0)
        self.textvariable = textvariable
        self.readonly = readonly
        self.entry = tk.Entry(
            self,
            textvariable=textvariable,
            borderwidth=0,
            highlightthickness=0,
            bg=THEME["input"],
            readonlybackground=THEME["input"],
            fg=THEME["text"],
            insertbackground=THEME["accent"],
            font=("SF Pro Text", 17),
        )
        if readonly:
            self.entry.configure(state="readonly")
        self._entry_window = self.create_window(15, 23, window=self.entry, anchor="w")
        self.bind("<Configure>", self._redraw)

    def _redraw(self, _event: tk.Event | None = None) -> None:
        self.delete("field")
        width = max(self.winfo_width(), 40)
        rounded_rectangle(self, 1, 1, width - 1, 45, 14, fill=THEME["input"], outline=THEME["line"], width=1, tags="field")
        self.tag_lower("field")
        self.itemconfigure(self._entry_window, width=max(width - 30, 1))


class RoundedSelect(tk.Canvas):
    # exibe as opções em um menu com rótulos personalizados
    def __init__(
        self,
        parent: tk.Misc,
        variable: tk.StringVar,
        values: list[str],
        width: int = 150,
        command=None,
        display_labels: dict[str, str] | None = None,
    ) -> None:
        super().__init__(parent, width=width, height=46, bg=THEME["panel"], highlightthickness=0, bd=0, cursor="pointinghand")
        self.variable = variable
        self.values = values
        self.command = command
        self.display_labels = display_labels or {}
        self.menu = tk.Menu(self, tearoff=0, bg=THEME["panel_soft"], fg=THEME["text"], activebackground=THEME["select_active"], activeforeground=THEME["accent"])
        for value in values:
            self.menu.add_command(label=self.display_labels.get(value, value), command=lambda selected=value: self._select(selected))
        self.bind("<Configure>", lambda _event: self._draw())
        self.bind("<Button-1>", self._open_menu)
        self.variable.trace_add("write", lambda *_args: self._draw())
        self.after_idle(self._draw)

    def _draw(self) -> None:
        self.delete("all")
        width = max(self.winfo_width(), 40)
        rounded_rectangle(self, 1, 1, width - 1, 45, 14, fill=THEME["input"], outline=THEME["line"], width=1)
        label = self._fit_label(self.display_labels.get(self.variable.get(), self.variable.get()), max(width - 44, 40))
        self.create_text(16, 23, text=label, anchor="w", fill=THEME["text"], font=("SF Pro Text", 13, "bold"))
        self.create_text(width - 19, 23, text="v", anchor="center", fill=THEME["muted"], font=("SF Pro Text", 13, "bold"))

    def _open_menu(self, _event: tk.Event) -> None:
        self.menu.tk_popup(self.winfo_rootx(), self.winfo_rooty() + self.winfo_height())

    def _select(self, value: str) -> None:
        self.variable.set(value)
        if self.command:
            self.command()

    @staticmethod
    def _fit_label(label: str, max_width: int) -> str:
        text_font = tkfont.Font(font=("SF Pro Text", 13, "bold"))
        if text_font.measure(label) <= max_width:
            return label
        compact = label
        while compact and text_font.measure(compact + "...") > max_width:
            compact = compact[:-1]
        return compact + "..."


class MoneyConvertApp(tk.Tk):
    # monta a janela principal e conecta a interface aos serviços
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1280x820")
        self.minsize(1120, 720)
        self.configure(bg=THEME["window"])

        self.rate_client = ExchangeRateClient()
        self.currency_options = CurrencyCatalog(self.rate_client).load()
        self.currency_labels = {option.code: option.label for option in self.currency_options}
        self.converter = CurrencyConverter(self.rate_client, supported_codes=set(self.currency_labels))
        self.history = ConversionHistory()
        self.currency_codes = list(self.currency_labels)

        self.amount_var = tk.StringVar(value="100")
        self.converted_amount_var = tk.StringVar(value="--")
        self.source_var = tk.StringVar(value="BRL")
        self.target_var = tk.StringVar(value="USD")
        self.period_var = tk.StringVar(value="Semanal")
        self.result_var = tk.StringVar(value="Pronto para salvar.")
        self.rate_var = tk.StringVar(value="Taxa aguardando conversao")
        self.current_rate_value_var = tk.StringVar(value="--")
        self.current_rate_label_var = tk.StringVar(value="Taxa atual")
        self.current_rate_source_var = tk.StringVar(value="Aguardando consulta")
        self.stats_var = tk.StringVar(value="Selecione um par de moedas para ver a variacao real.")
        self.chart_title_var = tk.StringVar(value="Variacao cambial")
        self.logo_source: tk.PhotoImage | None = None
        self.logo_image = self._load_logo()
        if self.logo_image:
            self.iconphoto(True, self.logo_image)
        self.auto_refresh_job: str | None = None
        self.chart_points: list[dict[str, object]] = []
        self.current_rate = 0.0

        self._configure_style()
        self._build_layout()
        self._refresh_history()
        self._refresh_current_rate()
        self._refresh_chart()
        self._schedule_auto_refresh()
        self.amount_var.trace_add("write", lambda *_args: self._update_converted_preview())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_logo(self) -> tk.PhotoImage | None:
        logo_path = resource_path("assets/logo-header.png")
        if not logo_path.exists():
            return None
        return tk.PhotoImage(file=str(logo_path))

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("SF Pro Text", 13), background=THEME["window"], foreground=THEME["text"])
        style.configure("App.TFrame", background=THEME["window"])
        style.configure("PanelBody.TFrame", background=THEME["panel"])
        style.configure("Title.TLabel", font=("SF Pro Display", 30, "bold"), background=THEME["window"], foreground=THEME["text"])
        style.configure("Subtitle.TLabel", font=("SF Pro Text", 13), background=THEME["window"], foreground=THEME["muted"])
        style.configure("PanelTitle.TLabel", font=("SF Pro Text", 15, "bold"), background=THEME["panel"], foreground=THEME["text"])
        style.configure("Muted.TLabel", font=("SF Pro Text", 12), background=THEME["panel"], foreground=THEME["muted"])
        style.configure("Result.TLabel", font=("SF Pro Display", 32, "bold"), background=THEME["panel"], foreground=THEME["accent"])
        style.configure("HeroRate.TLabel", font=("SF Pro Display", 38, "bold"), background=THEME["panel"], foreground=THEME["accent"])
        style.configure(
            "TCombobox",
            padding=8,
            fieldbackground=THEME["input"],
            background=THEME["input"],
            foreground=THEME["text"],
            bordercolor=THEME["line"],
            arrowcolor=THEME["muted"],
        )
        style.map("TCombobox", fieldbackground=[("readonly", THEME["input"])], foreground=[("readonly", THEME["text"])])
        style.configure(
            "TEntry",
            padding=9,
            fieldbackground=THEME["input"],
            foreground=THEME["text"],
            insertcolor=THEME["accent"],
            bordercolor=THEME["line"],
        )

    def _build_layout(self) -> None:
        # organiza cabeçalho, conversor, gráfico e histórico
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        content = ttk.Frame(self, style="App.TFrame", padding=30)
        content.grid(row=0, column=0, sticky="nsew")
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(1, weight=1)

        header = ttk.Frame(content, style="App.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        header.columnconfigure(1, weight=1)
        if self.logo_image:
            tk.Label(header, image=self.logo_image, bg=THEME["window"]).grid(row=0, column=0, rowspan=2, sticky="w", padx=(0, 14))
        ttk.Label(header, text="MoneyConvert", style="Title.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(
            header,
            text="Conversor de moedas com taxas online, historico salvo e graficos cambiais.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=1, sticky="w", pady=(4, 0))

        left = ttk.Frame(content, style="App.TFrame")
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 14))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(1, weight=1)

        self._build_converter_panel(left)
        self._build_chart_panel(left)
        self._build_history_panel(content)

    def _build_converter_panel(self, parent: ttk.Frame) -> None:
        # monta a cotação em destaque e os campos de conversão
        panel_shell = GlassPanel(parent, padding=22)
        panel_shell.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        panel_shell.configure(height=374)
        panel = panel_shell.body
        panel.columnconfigure((0, 1, 2), weight=1)

        ttk.Label(panel, textvariable=self.current_rate_label_var, style="Muted.TLabel").grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Label(panel, textvariable=self.current_rate_value_var, style="HeroRate.TLabel").grid(row=1, column=0, columnspan=3, sticky="w", pady=(2, 0))
        ttk.Label(panel, textvariable=self.current_rate_source_var, style="Muted.TLabel").grid(row=2, column=0, columnspan=3, sticky="w", pady=(0, 12))

        tk.Frame(panel, bg=THEME["line"], height=1).grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 16))

        ttk.Label(panel, text="Valor de origem", style="Muted.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 6))
        ttk.Label(panel, text="Moeda", style="Muted.TLabel").grid(row=4, column=2, sticky="w", pady=(0, 6))
        RoundedEntry(panel, textvariable=self.amount_var).grid(row=5, column=0, columnspan=2, sticky="ew", padx=(0, 12))
        RoundedSelect(
            panel,
            variable=self.source_var,
            values=self.currency_codes,
            command=self._refresh_market_data,
            display_labels=self.currency_labels,
        ).grid(row=5, column=2, sticky="ew")

        ttk.Label(panel, text="Valor convertido", style="Muted.TLabel").grid(row=6, column=0, columnspan=2, sticky="w", pady=(14, 6))
        ttk.Label(panel, text="Moeda", style="Muted.TLabel").grid(row=6, column=2, sticky="w", pady=(14, 6))
        RoundedEntry(panel, textvariable=self.converted_amount_var, readonly=True).grid(row=7, column=0, columnspan=2, sticky="ew", padx=(0, 12))
        RoundedSelect(
            panel,
            variable=self.target_var,
            values=self.currency_codes,
            command=self._refresh_market_data,
            display_labels=self.currency_labels,
        ).grid(row=7, column=2, sticky="ew")

        actions = ttk.Frame(panel, style="PanelBody.TFrame")
        actions.grid(row=8, column=0, columnspan=3, sticky="ew", pady=(18, 0))
        actions.columnconfigure(3, weight=1)
        RoundedButton(actions, text="Salvar historico", command=self.convert, fill=THEME["accent_dark"], active_fill="#26aaa0", width=154).grid(row=0, column=0, sticky="w")
        RoundedButton(actions, text="Inverter", command=self.swap_currencies, fill=THEME["panel_soft"], active_fill="#303642", width=112).grid(row=0, column=1, padx=10)
        RoundedButton(actions, text="Sincronizar", command=self._refresh_market_data, fill=THEME["panel_soft"], active_fill="#303642", width=126).grid(row=0, column=2, sticky="w")
        ttk.Label(actions, textvariable=self.result_var, style="Muted.TLabel").grid(row=0, column=3, sticky="e")

    def _build_chart_panel(self, parent: ttk.Frame) -> None:
        # monta os controles e a área de desenho do gráfico
        panel_shell = GlassPanel(parent, padding=22)
        panel_shell.grid(row=1, column=0, sticky="nsew")
        panel = panel_shell.body
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        top = ttk.Frame(panel, style="PanelBody.TFrame")
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(0, weight=1)
        ttk.Label(top, textvariable=self.chart_title_var, style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        RoundedSelect(top, variable=self.period_var, values=list(PERIOD_DAYS.keys()), width=130, command=self._refresh_chart).grid(row=0, column=1, sticky="e")

        ttk.Label(panel, textvariable=self.stats_var, style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(8, 10))
        self.chart_canvas = tk.Canvas(panel, height=220, bg=THEME["panel"], highlightthickness=0)
        self.chart_canvas.grid(row=2, column=0, sticky="nsew")
        self.chart_canvas.bind("<Motion>", self._show_chart_hover)
        self.chart_canvas.bind("<Leave>", lambda _event: self.chart_canvas.delete("hover"))

    def _build_history_panel(self, parent: ttk.Frame) -> None:
        # monta a lista rolável de conversões salvas
        panel_shell = GlassPanel(parent, padding=18)
        panel_shell.grid(row=1, column=1, sticky="nsew")
        panel = panel_shell.body
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        header = ttk.Frame(panel, style="PanelBody.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Historico", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        RoundedButton(header, text="Limpar", command=self.clear_history, fill=THEME["panel_soft"], active_fill="#303642", width=86).grid(row=0, column=1, sticky="e")
        self.history_canvas = tk.Canvas(panel, bg=THEME["panel"], highlightthickness=0, bd=0)
        self.history_canvas.grid(row=1, column=0, sticky="nsew")
        self.history_scrollbar = tk.Scrollbar(panel, orient="vertical", command=self.history_canvas.yview)
        self.history_scrollbar.grid(row=1, column=1, sticky="ns", padx=(8, 0))
        self.history_list = tk.Frame(self.history_canvas, bg=THEME["panel"])
        self.history_list.columnconfigure(0, weight=1)
        self.history_window_id = self.history_canvas.create_window((0, 0), window=self.history_list, anchor="nw")
        self.history_canvas.configure(yscrollcommand=self.history_scrollbar.set)
        self.history_canvas.bind("<Configure>", self._resize_history_canvas)
        self.history_list.bind("<Configure>", lambda _event: self.history_canvas.configure(scrollregion=self.history_canvas.bbox("all")))
        self.history_canvas.bind_all("<MouseWheel>", self._scroll_history)
        self.history_canvas.bind_all("<Button-4>", self._scroll_history)
        self.history_canvas.bind_all("<Button-5>", self._scroll_history)

    def _resize_history_canvas(self, event: tk.Event) -> None:
        self.history_canvas.itemconfigure(self.history_window_id, width=max(event.width, 1))

    def _scroll_history(self, event: tk.Event) -> None:
        if not hasattr(self, "history_canvas"):
            return
        if not self._is_pointer_over_history(event):
            return
        if getattr(event, "num", None) == 4:
            units = -1
        elif getattr(event, "num", None) == 5:
            units = 1
        else:
            delta = getattr(event, "delta", 0)
            if delta == 0:
                return
            units = -1 if delta > 0 else 1
        self.history_canvas.yview_scroll(units, "units")

    def _is_pointer_over_history(self, event: tk.Event) -> bool:
        x = getattr(event, "x_root", self.winfo_pointerx())
        y = getattr(event, "y_root", self.winfo_pointery())
        left = self.history_canvas.winfo_rootx()
        top = self.history_canvas.winfo_rooty()
        right = left + self.history_canvas.winfo_width()
        bottom = top + self.history_canvas.winfo_height()
        return left <= x <= right and top <= y <= bottom

    def convert(self) -> None:
        # salva a conversão válida e atualiza os painéis
        try:
            result = self.converter.convert(self.amount_var.get(), self.source_var.get(), self.target_var.get())
        except ValidationError as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.rate_var.set("Corrija os dados da conversao.")
            return

        self.history.append(result)
        self._show_result(result)
        self._refresh_history()
        self._refresh_chart()

    def swap_currencies(self) -> None:
        source = self.source_var.get()
        self.source_var.set(self.target_var.get())
        self.target_var.set(source)
        self._refresh_market_data()

    def _refresh_market_data(self) -> None:
        self._refresh_current_rate()
        self._refresh_chart()

    def _show_result(self, result: ConversionResult) -> None:
        self.result_var.set(
            f"{result.amount:,.2f} {result.source_currency} = {result.converted_amount:,.2f} {result.target_currency}"
        )
        self._set_current_rate(result.source_currency, result.target_currency, result.rate, result.online)

    def _refresh_current_rate(self) -> None:
        # atualiza a cotação principal conforme o par selecionado
        source_currency = self.source_var.get()
        target_currency = self.target_var.get()
        if source_currency == target_currency:
            return
        try:
            rate, online = self.converter.rate_client.get_rate(source_currency, target_currency)
        except ExchangeAPIError:
            self.current_rate_label_var.set(f"1 {source_currency} equivale a")
            self.current_rate_value_var.set("--")
            self.current_rate_source_var.set("sem dados para este par")
            self.converted_amount_var.set("--")
            return
        self._set_current_rate(source_currency, target_currency, rate, online)

    def clear_history(self) -> None:
        if not messagebox.askyesno(APP_NAME, "Deseja limpar todo o historico de conversoes?"):
            return
        self.history.clear()
        self._refresh_history()
        self.result_var.set("Historico limpo.")

    def _set_current_rate(self, source_currency: str, target_currency: str, rate: float, online: bool) -> None:
        self.current_rate = rate
        self.current_rate_label_var.set(f"1 {source_currency} equivale a")
        self.current_rate_value_var.set(f"{rate:.4f} {target_currency}")
        self.current_rate_source_var.set("dados online" if online else "fallback local")
        source = "online" if online else "fallback local"
        self.rate_var.set(f"1 {source_currency} = {rate:.6f} {target_currency} ({source})")
        self._update_converted_preview()

    def _update_converted_preview(self) -> None:
        try:
            amount = float(self.amount_var.get().strip().replace(",", "."))
        except ValueError:
            self.converted_amount_var.set("--")
            return
        if amount <= 0 or self.current_rate <= 0:
            self.converted_amount_var.set("--")
            return
        self.converted_amount_var.set(f"{amount * self.current_rate:,.2f}")

    def _refresh_history(self) -> None:
        # recria a lista com os registros mais recentes
        for child in self.history_list.winfo_children():
            child.destroy()

        tk.Label(
            self.history_list,
            text="Ultimas conversoes",
            bg=THEME["panel"],
            fg=THEME["faint"],
            font=("SF Pro Text", 10, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        rows = self.history.load_recent()
        if not rows:
            empty = tk.Canvas(self.history_list, height=58, bg=THEME["panel"], highlightthickness=0, bd=0)
            empty.grid(row=1, column=0, sticky="ew")
            empty.bind(
                "<Configure>",
                lambda event: self._draw_empty_history(event.widget),
            )
            return

        for index, row in enumerate(rows, start=1):
            pair = f"{row['source_currency']} -> {row['target_currency']}"
            self._create_history_row(
                self.history_list,
                index,
                row["timestamp"].replace("T", " ")[:16],
                pair,
                self._format_history_result(row["amount"], row["converted_amount"], row["target_currency"]),
            )

    def _draw_empty_history(self, canvas: tk.Canvas) -> None:
        canvas.delete("all")
        width = max(canvas.winfo_width(), 260)
        rounded_rectangle(canvas, 1, 1, width - 1, 57, 14, fill=THEME["panel_soft"], outline=THEME["line"])
        canvas.create_text(
            16,
            29,
            text="Nenhuma conversao salva ainda.",
            anchor="w",
            fill=THEME["muted"],
            font=("SF Pro Text", 12),
        )

    def _create_history_row(self, parent: tk.Frame, row_index: int, date_text: str, pair: str, result: str) -> None:
        canvas = tk.Canvas(parent, height=58, bg=THEME["panel"], highlightthickness=0, bd=0)
        canvas.grid(row=row_index, column=0, sticky="ew", pady=4)
        canvas.bind("<Configure>", lambda event: self._draw_history_row(event.widget, date_text, pair, result))

    def _draw_history_row(self, canvas: tk.Canvas, date_text: str, pair: str, result: str) -> None:
        canvas.delete("all")
        width = max(canvas.winfo_width(), 300)
        rounded_rectangle(canvas, 1, 1, width - 1, 57, 14, fill=THEME["panel_soft"], outline=THEME["line"])
        date_font = ("SF Pro Text", 10)
        pair_font = ("SF Pro Text", 11, "bold")
        result_font = ("SF Pro Text", 11, "bold")
        canvas.create_text(14, 18, text=date_text, anchor="w", fill=THEME["muted"], font=date_font)
        canvas.create_text(14, 39, text=pair, anchor="w", fill=THEME["accent"], font=pair_font)
        result_text = self._fit_text(result, result_font, max(int(width * 0.54), 120))
        canvas.create_text(width - 14, 39, text=result_text, anchor="e", fill=THEME["text"], font=result_font)

    def _fit_text(self, text: str, font: tuple, max_width: int) -> str:
        text_font = tkfont.Font(font=font)
        if text_font.measure(text) <= max_width:
            return text
        ellipsis = "..."
        shortened = text
        while shortened and text_font.measure(shortened + ellipsis) > max_width:
            shortened = shortened[:-1]
        return shortened + ellipsis

    def _format_history_result(self, amount: str, converted: str, currency: str) -> str:
        return f"{self._compact_money(amount)} -> {self._compact_money(converted)} {currency}"

    @staticmethod
    def _compact_money(value: str) -> str:
        try:
            number = float(value)
        except ValueError:
            return value
        if abs(number) >= 1000:
            return f"{number:,.0f}"
        if number == int(number):
            return f"{number:.0f}"
        return f"{number:.2f}"

    def _refresh_chart(self) -> None:
        # busca os dados do período selecionado e redesenha o gráfico
        days = PERIOD_DAYS[self.period_var.get()]
        source_currency = self.source_var.get()
        target_currency = self.target_var.get()
        self.chart_title_var.set(f"{source_currency} -> {target_currency} nos ultimos {days} dias")
        try:
            points, stats, online = self.converter.chart_data(source_currency, target_currency, days)
        except ValidationError:
            return

        self._draw_chart(points, online)
        self._show_stats(stats, online)

    def _schedule_auto_refresh(self) -> None:
        if self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
        self.auto_refresh_job = self.after(AUTO_REFRESH_MS, self._auto_refresh)

    def _auto_refresh(self) -> None:
        self._refresh_chart()
        self._schedule_auto_refresh()

    def _on_close(self) -> None:
        if self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
            self.auto_refresh_job = None
        self.destroy()

    def _show_stats(self, stats: ChartStats, online: bool) -> None:
        source = "dados reais da API" if online else "fallback local: sem internet/API"
        direction = "alta" if stats.variation > 0 else "queda" if stats.variation < 0 else "estavel"
        self.stats_var.set(
            f"{direction.capitalize()} de {stats.variation:+.2f}%   Min {stats.low:.4f}   Max {stats.high:.4f}   Fonte: {source}"
        )

    def _draw_chart(self, points: list[tuple[object, float]], online: bool) -> None:
        # ajusta a escala para destacar a variação real do período
        canvas = self.chart_canvas
        canvas.delete("all")
        self.chart_points = []
        width = max(canvas.winfo_width(), 620)
        height = max(canvas.winfo_height(), 220)
        left_padding = 54
        right_padding = 24
        top_padding = 26
        bottom_padding = 34

        if len(points) < 2:
            canvas.create_text(width / 2, height / 2, text="Sem dados para o periodo.", fill=THEME["muted"], font=("SF Pro Text", 13))
            return

        values = [value for _, value in points]
        low = min(values)
        high = max(values)
        spread = high - low
        if spread == 0:
            spread = max(high * 0.01, 0.0001)
            low -= spread / 2
            high += spread / 2
        else:
            padding = spread * 0.12
            low -= padding
            high += padding
            spread = high - low

        chart_width = width - left_padding - right_padding
        chart_height = height - top_padding - bottom_padding
        for step in range(4):
            y = top_padding + step * (chart_height / 3)
            canvas.create_line(left_padding, y, width - right_padding, y, fill=THEME["line"])
            label_value = high - step * (spread / 3)
            canvas.create_text(8, y, text=f"{label_value:.4f}", anchor="w", fill=THEME["muted"], font=("SF Pro Text", 10))
        canvas.create_line(left_padding, top_padding, left_padding, height - bottom_padding, fill=THEME["line"])

        coordinates = []
        for index, (point_date, value) in enumerate(points):
            x = left_padding + index * (chart_width / (len(values) - 1))
            y = height - bottom_padding - ((value - low) / spread) * chart_height
            coordinates.extend([x, y])
            self.chart_points.append({"x": x, "y": y, "date": point_date, "value": value})

        fill_points = [coordinates[0], height - bottom_padding, *coordinates, coordinates[-2], height - bottom_padding]
        canvas.create_polygon(*fill_points, fill="#173836", outline="")
        canvas.create_line(*coordinates, fill=THEME["accent"], width=3, smooth=False)
        first_x, first_y = coordinates[0], coordinates[1]
        last_x, last_y = coordinates[-2], coordinates[-1]
        canvas.create_oval(first_x - 3, first_y - 3, first_x + 3, first_y + 3, fill=THEME["accent"], outline="")
        canvas.create_oval(last_x - 4, last_y - 4, last_x + 4, last_y + 4, fill=THEME["coral"], outline="")

        first_date = points[0][0].strftime("%d/%m")
        last_date = points[-1][0].strftime("%d/%m")
        canvas.create_text(left_padding, height - 10, text=first_date, anchor="w", fill=THEME["faint"], font=("SF Pro Text", 10))
        canvas.create_text(width - right_padding, height - 10, text=last_date, anchor="e", fill=THEME["faint"], font=("SF Pro Text", 10))
        if not online:
            canvas.create_text(
                width - right_padding,
                top_padding - 12,
                text="offline",
                anchor="e",
                fill=THEME["coral"],
                font=("SF Pro Text", 10, "bold"),
            )

    def _show_chart_hover(self, event: tk.Event) -> None:
        # destaca o ponto mais próximo da posição do cursor
        if not self.chart_points:
            return
        canvas = self.chart_canvas
        nearest = min(self.chart_points, key=lambda point: abs(float(point["x"]) - event.x))
        x = float(nearest["x"])
        y = float(nearest["y"])
        point_date = nearest["date"]
        value = float(nearest["value"])
        canvas.delete("hover")
        canvas.create_line(x, 26, x, canvas.winfo_height() - 34, fill="#6f7683", dash=(2, 3), tags="hover")
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=THEME["accent"], outline=THEME["panel"], width=2, tags="hover")
        tooltip = f"{value:.4f}  {point_date.strftime('%d/%m/%Y')}"
        text_width = tkfont.Font(font=("SF Pro Text", 11, "bold")).measure(tooltip)
        box_width = text_width + 24
        box_height = 32
        box_x = min(max(x - box_width / 2, 58), canvas.winfo_width() - box_width - 18)
        box_y = max(y - 48, 8)
        rounded_rectangle(canvas, int(box_x), int(box_y), int(box_x + box_width), int(box_y + box_height), 8, fill="#15181d", outline=THEME["line"], tags="hover")
        canvas.create_text(box_x + 12, box_y + 16, text=tooltip, anchor="w", fill=THEME["text"], font=("SF Pro Text", 11, "bold"), tags="hover")


def main() -> None:
    app = MoneyConvertApp()
    app.mainloop()
