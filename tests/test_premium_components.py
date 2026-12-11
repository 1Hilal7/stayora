import tkinter as tk
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from tkinter import ttk
from unittest import TestCase
from unittest.mock import Mock, patch

from app import App
from core.hotel_service import HotelService
from core.repository import JsonRepository
from ui.admin.login import AdminLoginPage
from ui.admin.panel import AdminPanel
from ui.charts import OccupancyDonut, WeeklyOccupancyChart
from ui.components import (
    BarChart, Card, DonutChart, KPICard, PageHeading, RoomIllustration,
    ScrollableFrame, Sidebar, StatusBadge, Topbar, draw_icon, draw_logo,
)
from ui.customer.panel import CustomerPanel
from ui.home import HomePage
from ui.theme import COLORS, apply_theme


class PremiumTkTests(TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tk ekranı kullanılamıyor: {error}")
        self.addCleanup(self.root.destroy)
        self.root.geometry("960x640")
        apply_theme(self.root)

    def _window_sizes(self):
        max_width, max_height = self.root.maxsize()
        tested = set()
        for width, height in ((960, 640), (1200, 760), (1440, 900)):
            target = f"{width}x{height}"
            size = f"{min(width, max_width)}x{min(height, max_height)}"
            if size != target:
                with self.subTest(requested=target):
                    self.skipTest(
                        f"{target} doğrulanamadı. Tk sınırı {max_width}x{max_height}. "
                        f"Yerleşim kontrolü {size} boyutunda."
                    )
            if size not in tested:
                tested.add(size)
                yield size

    def _assert_inside(self, widget, container):
        self.assertTrue(widget.winfo_ismapped())
        x = widget.winfo_rootx() - container.winfo_rootx()
        y = widget.winfo_rooty() - container.winfo_rooty()
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)
        self.assertLessEqual(x + widget.winfo_width(), container.winfo_width())
        self.assertLessEqual(y + widget.winfo_height(), container.winfo_height())

    @staticmethod
    def _descendants(parent):
        for child in parent.winfo_children():
            yield child
            yield from PremiumTkTests._descendants(child)

    def test_logo_scales_with_five_distinct_gold_stars(self):
        canvas = tk.Canvas(self.root)
        for size in (40, 56, 152):
            with self.subTest(size=size):
                canvas.delete("all")
                items = draw_logo(canvas, 12, 18, size)
                self.assertIsInstance(items, tuple)
                self.assertEqual(items, canvas.find_all())
                stars = canvas.find_withtag("stayora-star")
                self.assertEqual(len(stars), 5)
                last_right = 12
                for star in stars:
                    self.assertEqual(canvas.type(star), "polygon")
                    self.assertEqual(canvas.itemcget(star, "fill"), COLORS["accent"])
                    coordinates = canvas.coords(star)
                    horizontal, vertical = coordinates[::2], coordinates[1::2]
                    self.assertGreater(min(horizontal), last_right)
                    self.assertGreater(min(vertical), 18 + size * .75)
                    self.assertLess(max(vertical), 18 + size)
                    last_right = max(horizontal)
                x1, y1, x2, y2 = canvas.bbox("all")
                self.assertGreaterEqual(x1, 12)
                self.assertGreaterEqual(y1, 18)
                self.assertLessEqual(x2, 12 + size)
                self.assertLessEqual(y2, 18 + size)

    def test_sidebar_selection_and_exit(self):
        navigate, exit_command = Mock(), Mock()
        sidebar = Sidebar(self.root, "Yönetim Merkezi", ["Odalar", "Raporlar"],
                          navigate, "Oturumu Kapat", exit_command)
        sidebar.pack(fill="y")
        sidebar.select("Odalar")
        self.assertEqual(sidebar.buttons["Odalar"].cget("style"), "Active.Sidebar.TButton")
        sidebar.select("Raporlar")
        self.assertEqual(sidebar.buttons["Odalar"].cget("style"), "Sidebar.TButton")
        report = sidebar.buttons["Raporlar"]
        self.assertEqual(report.cget("style"), "Active.Sidebar.TButton")
        self.root.update()
        report.focus_force()
        report.event_generate("<Return>")
        navigate.assert_called_once_with("Raporlar")
        sidebar.exit_button.invoke()
        exit_command.assert_called_once_with()

    def test_topbar_wraps_menu_and_dispatches_callbacks(self):
        pages = ["Odaları İncele", "Uygun Oda Ara", "Rezervasyon Yap",
                 "Rezervasyon Sorgula", "Rezervasyon Detayları", "Rezervasyon Geçmişi"]
        navigate, home = Mock(), Mock()
        bar = Topbar(self.root, "Müşteri Paneli", pages, navigate, "Ana Sayfa", home)
        bar.pack(fill="x")
        self.root.update()
        bar.select(pages[-1])
        self.root.update()
        self.assertGreater(bar.exit_button.winfo_y(), bar.buttons[pages[0]].winfo_y())
        previous = bar.buttons[pages[0]]
        for name in pages:
            button = bar.buttons[name]
            self._assert_inside(button, bar)
            if button is not previous:
                self.assertEqual(previous.tk_focusNext(), button)
            previous = button
            button.invoke()
        self.assertEqual(previous.tk_focusNext(), bar.exit_button)
        self.assertEqual([call.args[0] for call in navigate.call_args_list], pages)
        self.assertEqual(previous.cget("style"), "Active.Topbar.TButton")
        self._assert_inside(bar.exit_button, bar)
        bar.exit_button.invoke()
        home.assert_called_once_with()

    def test_home_callbacks_and_keyboard_focus_at_all_sizes(self):
        app = Mock()
        page = HomePage(self.root, app, None)
        page.pack(fill="both", expand=True)

        widgets = list(self._descendants(page))
        customer, admin = (widget for widget in widgets if isinstance(widget, ttk.Button))
        canvases = [widget for widget in widgets if isinstance(widget, tk.Canvas)]
        labels = [widget for widget in widgets if isinstance(widget, ttk.Label)]
        self.assertIn("Konaklamanın\nyeni deneyimi.", [label.cget("text") for label in labels])
        self.assertEqual(customer.cget("style"), "Primary.TButton")
        self.assertEqual(admin.cget("style"), "Secondary.TButton")
        for size in self._window_sizes():
            with self.subTest(size=size):
                self.root.geometry(size)
                self.root.update()
                self.assertEqual(f"{page.winfo_width()}x{page.winfo_height()}", size)
                for widget in (*labels, *canvases, customer, admin):
                    self._assert_inside(widget, widget.master)
                    self._assert_inside(widget, page)
                    self.assertGreaterEqual(widget.winfo_width(), widget.winfo_reqwidth())
                    self.assertGreaterEqual(widget.winfo_height(), widget.winfo_reqheight())
                self.assertEqual(customer.winfo_width(), admin.winfo_width())
                self.assertEqual(customer.master.winfo_height(), admin.master.winfo_height())
                self.assertEqual(sum(len(canvas.find_withtag("stayora-star")) for canvas in canvases), 5)
                for canvas in canvases:
                    x1, y1, x2, y2 = canvas.bbox("all")
                    self.assertGreaterEqual(x1, 0)
                    self.assertGreaterEqual(y1, 0)
                    self.assertLessEqual(x2, canvas.winfo_width())
                    self.assertLessEqual(y2, canvas.winfo_height())
                customer.focus_force()
                self.root.update()
                self.assertEqual(self.root.focus_get(), customer)
                self.assertEqual(customer.tk_focusNext(), admin)
                self.assertEqual(admin.tk_focusPrev(), customer)
        customer.event_generate("<Return>")
        admin.focus_force()
        admin.event_generate("<Return>")
        app.show_customer.assert_called_once_with()
        app.show_admin_login.assert_called_once_with()

    def test_scroll_updates_width_region_and_removes_only_its_wheel_binding(self):
        other = self.root.bind("<MouseWheel>", lambda event: None, add="+")
        frame = ScrollableFrame(self.root)
        frame.pack(fill="both", expand=True)
        for index in range(55):
            ttk.Label(frame.content, text=f"Oda {index}").pack(anchor="w")
        self.root.update()
        self.assertEqual(frame.content.winfo_width(), frame.canvas.winfo_width() - 2)
        self.assertGreater(frame.content.winfo_height(), frame.canvas.winfo_height())
        frame.canvas.event_generate("<MouseWheel>", delta=-120, x=10, y=10)
        self.assertGreater(frame.canvas.yview()[0], 0)
        self.root.geometry("1200x760")
        self.root.update()
        self.assertEqual(frame.content.winfo_width(), frame.canvas.winfo_width() - 2)
        binding = frame._wheel_bindings["<MouseWheel>"]
        frame.destroy()
        self.root.update()
        remaining = self.root.bind("<MouseWheel>")
        self.assertIn(other, remaining)
        self.assertNotIn(binding, remaining)
        self.assertEqual(self.root.tk.call("info", "commands", binding), "")

    def test_heading_card_kpi_and_status_update(self):
        heading = PageHeading(self.root)
        heading.show("Başlık", "Açıklama")
        self.assertEqual(heading.title.cget("text"), "Başlık")
        self.assertEqual(heading.description.cget("text"), "Açıklama")
        card = Card(self.root, "Oda", description="Tek kişilik")
        self.assertEqual(card.description_label.cget("text"), "Tek kişilik")
        kpi = KPICard(self.root, "Dolu", 0, status="occupied")
        kpi.pack()
        self.root.update()
        self.assertEqual(str(kpi.value_label.cget("text")), "0")
        self.assertEqual(kpi.status_badge.cget("text"), "Dolu")
        kpi.set_data("Müsait", 7, "Seçili tarih", status="available")
        self.assertEqual(str(kpi.value_label.cget("text")), "7")
        self.assertEqual(kpi.status_badge.cget("text"), "Müsait")
        kpi.set_data("Toplam")
        self.root.update()
        self.assertFalse(kpi.status_badge.winfo_ismapped())
        self.assertFalse(kpi.value_label.winfo_ismapped())
        self.assertFalse(kpi.description_label.winfo_ismapped())

    def test_status_badge_labels_and_rejects_unknown_status(self):
        badge = StatusBadge(self.root)
        labels = {"active": "Aktif", "cancelled": "İptal edildi", "staying": "Konaklıyor",
                  "upcoming": "Gelecek", "completed": "Tamamlandı", "occupied": "Dolu",
                  "available": "Müsait"}
        for status, label in labels.items():
            badge.set_status(status)
            self.assertEqual(badge.cget("text"), label)
            self.assertTrue(ttk.Style(self.root).lookup(badge.cget("style"), "background"))
        with self.assertRaises(ValueError):
            badge.set_status("unknown")
        self.assertEqual(badge.cget("text"), "Müsait")

    @staticmethod
    def _canvas_text(chart):
        return [chart.itemcget(item, "text") for item in chart.find_all()
                if chart.type(item) == "text"]

    def test_donut_empty_zero_and_full_circle(self):
        chart = DonutChart(self.root)
        self.assertIn("Veri yok", self._canvas_text(chart))
        chart.set_data([("Dolu", 0), ("Müsait", 0)])
        self.assertIn("Değer yok", self._canvas_text(chart))
        self.assertIn("Dolu: 0", self._canvas_text(chart))
        chart.set_data([("Dolu", 7, COLORS["success"])])
        self.assertIn("Dolu: 7", self._canvas_text(chart))
        self.assertTrue(any(chart.type(item) == "oval" and
                            chart.itemcget(item, "fill") == COLORS["success"]
                            for item in chart.find_all()))

    def test_bar_update_and_resize_clear_previous_canvas_items(self):
        chart = BarChart(self.root, [("Pzt", 20)], width=400, height=240)
        chart.pack(fill="both", expand=True)
        self.root.update()
        old_items = set(chart.find_all())
        chart.set_data([("Sal", 25), ("Çar", 40)])
        self.assertFalse(old_items.intersection(chart.find_all()))
        self.assertIn("1. Sal: 25", self._canvas_text(chart))
        old_coords = [chart.coords(item) for item in chart.find_all()]
        old_items = set(chart.find_all())
        self.root.geometry("1200x760")
        self.root.update()
        self.assertFalse(old_items.intersection(chart.find_all()))
        self.assertNotEqual(old_coords, [chart.coords(item) for item in chart.find_all()])
        self.assertIn("2. Çar: 40", self._canvas_text(chart))
        chart.set_data([])
        self.assertEqual(self._canvas_text(chart), ["Veri yok"])

    def test_invalid_chart_data_preserves_previous_drawing(self):
        for chart_type in (BarChart, DonutChart):
            chart = chart_type(self.root, [("Geçerli", 3)])
            items = chart.find_all()
            for bad in (None, "", {}, [("A", True)], [("A", "3")], [("A", -1)],
                        [("A", float("nan"))], [("A", float("inf"))],
                        [("A", 3, "not-a-tk-color")], [("", 3)], [("A",)]):
                with self.subTest(chart=chart_type, data=bad):
                    with self.assertRaises(ValueError):
                        chart.set_data(bad)
                    self.assertEqual(chart.find_all(), items)

    def test_room_illustrations_are_distinct_and_resize(self):
        drawing = RoomIllustration(self.root, "single")
        drawing.pack(fill="both", expand=True)
        self.root.update()
        shapes = set()
        for room_type in ("single", "double", "family", "suite"):
            drawing.set_room_type(room_type)
            shapes.add(tuple(tuple(drawing.coords(item)) for item in drawing.find_all()))
        self.assertEqual(len(shapes), 4)
        items = set(drawing.find_all())
        with self.assertRaises(ValueError):
            drawing.set_room_type("unknown")
        self.assertEqual(items, set(drawing.find_all()))
        self.root.geometry("1200x760")
        self.root.update()
        self.assertFalse(items.intersection(drawing.find_all()))
        for name in ("room", "reservation", "guest", "admin", "report"):
            self.assertTrue(draw_icon(drawing, name, 0, 0))

    def test_existing_styles_are_configured(self):
        style = ttk.Style(self.root)
        names = (
            "TEntry", "TCombobox", "TButton", "Title.TLabel", "Subtitle.TLabel", "Card.TFrame",
            "Card.TLabelframe", "Card.TLabelframe.Label", "CardBody.TLabel", "CardMuted.TLabel",
            "Section.TLabel", "Metric.TLabel", "Status.TLabel", "Success.Status.TLabel",
            "Danger.Status.TLabel", "Success.CardBody.TLabel", "Danger.CardBody.TLabel",
            "Quote.CardBody.TLabel", "Primary.TButton", "Secondary.TButton", "Danger.TButton",
            "Sidebar.TFrame", "Sidebar.TButton", "Active.Sidebar.TButton", "Brand.TLabel",
            "BrandSubtitle.TLabel", "HomeBrand.TLabel", "HomeBrandBody.TLabel", "HomeTitle.TLabel",
            "Occupancy.Horizontal.TProgressbar", "App.Treeview", "App.Treeview.Heading",
        )
        for name in names:
            with self.subTest(name=name):
                self.assertTrue(style.configure(name))
        for name in ("Primary.TButton", "Sidebar.TButton", "Active.Topbar.TButton"):
            for state in ("focus", "active", "disabled", "pressed"):
                self.assertTrue(style.lookup(name, "background", (state,)))
        self.assertEqual(style.lookup("Primary.TButton", "foreground"), COLORS["navy"])

    def test_occupancy_charts_use_dates_and_absolute_percentages(self):
        days = [(f"{day:02d}/12", 25) for day in range(1, 8)]
        chart = WeeklyOccupancyChart(self.root, days, width=340, height=220)
        text = self._canvas_text(chart)
        for label, _ in days:
            self.assertIn(label, text)
        self.assertIn("%100", text)
        self.assertIn("%0", text)

        def first_height():
            bar = next(item for item in chart.find_all() if chart.type(item) == "rectangle")
            _, top, _, bottom = chart.coords(bar)
            return bottom - top

        low = first_height()
        chart.set_data([(day, 100) for day, _ in days])
        self.assertGreater(low, 0)
        self.assertAlmostEqual(first_height(), low * 4)
        donut = OccupancyDonut(self.root, [("Dolu", 1), ("Müsait", 3)])
        self.assertIn("%25,0", self._canvas_text(donut))

    def test_small_window_results_actions_and_admin_tables(self):
        with TemporaryDirectory() as directory:
            service = HotelService(JsonRepository(Path(directory) / "hotel.json"))
            panel = CustomerPanel(self.root, Mock(), service)
            panel.pack(fill="both", expand=True)
            panel.show_page("Uygun Oda Ara")
            search = panel.room_search_page
            search.check_in_var.set("2026-12-10")
            search.check_out_var.set("2026-12-12")
            search.guest_count_var.set("2")
            search.search()
            self.root.update()
            table = search.results.table
            row, = table.get_children()
            self.assertEqual(table.yview(), (0.0, 1.0))
            _, y, _, height = table.bbox(row)
            self.assertLessEqual(y + height, table.winfo_height())
            self._assert_inside(search.reserve_button, search)
            search.results.show_catalog_view("cards")
            self.root.update()
            self.assertGreater(search.results.catalog_scroller.canvas.winfo_height(), 80)
            search.select_room_from_card("101")
            search.reserve_button.invoke()
            booking = panel.booking_page
            for field, text in (("first_name", "Demo"), ("last_name", "Test"),
                                ("phone", "05550000001")):
                booking.entries[field].insert(0, text)
            with patch("ui.customer.booking.messagebox.askyesno", return_value=True):
                booking.show_quote()
            self.root.update()
            self._assert_inside(booking.status, booking)
            self._assert_inside(booking.result, booking)
            panel.show_page("Rezervasyon Sorgula")
            lookup = panel.reservation_lookup_page
            lookup.reservation_number_entry.insert(0, booking.reservation_number.get())
            lookup.lookup_reservation()
            self.root.update()
            for button in (lookup.cancel_button, lookup.copy_button):
                self._assert_inside(button, lookup)
            panel.destroy()

            service.login("admin", "Stayora123!")
            admin = AdminPanel(self.root, Mock(), service)
            admin.pack(fill="both", expand=True)
            for title in ("Rezervasyonlar", "Müşteriler"):
                admin.show_page(title)
                self.root.update()
                table = admin.page.table
                row, = table.get_children()
                table.selection_set(row)
                self.root.update()
                self._assert_inside(table, admin.page)
                self.assertEqual(table.yview(), (0.0, 1.0))
                self._assert_inside(admin.page.detail_card, admin.page.controls.canvas)

    def test_existing_panels_and_all_routes_with_real_service_at_all_sizes(self):
        with TemporaryDirectory() as directory:
            source = Path(__file__).resolve().parents[1] / "data" / "hotel.json"
            seed = Path(directory) / "hotel.json"
            copyfile(source, seed)
            service = HotelService(JsonRepository(seed))
            # Use the Tk instance from setUp and point the application at the temporary JSON.
            with patch("app.tk.Tk", return_value=self.root), patch(
                "app.HotelService", return_value=service
            ):
                app = App()
            for size in self._window_sizes():
                with self.subTest(size=size):
                    self.root.geometry(size)
                    customer_entry, _ = (widget for widget in self._descendants(app.page)
                                         if isinstance(widget, ttk.Button))
                    customer_entry.invoke()
                    self.assertIsInstance(app.page, CustomerPanel)
                    self.root.update()
                    for name, button in app.page.sidebar.buttons.items():
                        self._assert_inside(button, app.page)
                        button.invoke()
                        self.root.update()
                        self.assertEqual(app.page.heading.title.cget("text"), name)
                    app.page.sidebar.exit_button.invoke()
                    self.assertIsInstance(app.page, HomePage)
                    _, admin_entry = (widget for widget in self._descendants(app.page)
                                      if isinstance(widget, ttk.Button))
                    admin_entry.invoke()
                    self.assertIsInstance(app.page, AdminLoginPage)
                    self.assertTrue(service.login(username="admin", password="Stayora123!"))
                    app.show_admin()
                    self.assertIsInstance(app.page, AdminPanel)
                    self.root.update()
                    self.assertEqual(f"{app.page.winfo_width()}x{app.page.winfo_height()}", size)
                    for name, button in app.page.menu_buttons.items():
                        self._assert_inside(button, app.page)
                        button.invoke()
                        self.root.update()
                        self.assertEqual(app.page.heading.title.cget("text"), name)
                        self._assert_inside(app.page.page, app.page)
                    app.page.sidebar.exit_button.invoke()
                    self.assertIsInstance(app.page, HomePage)
                    self.assertFalse(service.is_admin())
            self.assertEqual(seed.read_bytes(), source.read_bytes())
