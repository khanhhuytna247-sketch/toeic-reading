"""Draw the Part 7 image passages of the DEMO tests (tables, chart, form).

Not used at runtime: the PNG files are committed. To redraw them (Pillow is
only needed here, it is not a backend dependency), from backend/:

    uv run --with pillow python scripts/make_demo_images.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "app" / "toeic" / "demo" / "images"
INK = (33, 37, 41)
ACCENT = (30, 90, 168)
LIGHT = (232, 240, 250)
GRID = (190, 198, 210)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "arialbd.ttf" if bold else "arial.ttf"
    for path in (Path("C:/Windows/Fonts") / name, Path("/usr/share/fonts") / name):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def table(
    name: str,
    title: str,
    head: list[str],
    rows: list[list[str]],
    widths: list[int],
    notes: list[str],
) -> None:
    pad, row_h = 30, 46
    width = sum(widths) + 2 * pad
    height = 110 + row_h * (len(rows) + 1) + 34 * len(notes) + 40
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 78], fill=ACCENT)
    d.text((pad, 22), title, font=font(28, True), fill="white")
    y = 100
    x = pad
    d.rectangle([pad, y, width - pad, y + row_h], fill=LIGHT)
    for text, w in zip(head, widths, strict=True):
        d.text((x + 10, y + 12), text, font=font(20, True), fill=INK)
        x += w
    for row in rows:
        y += row_h
        d.line([pad, y, width - pad, y], fill=GRID, width=1)
        x = pad
        for text, w in zip(row, widths, strict=True):
            d.text((x + 10, y + 12), text, font=font(20), fill=INK)
            x += w
    y += row_h
    d.line([pad, y, width - pad, y], fill=GRID, width=1)
    y += 18
    for note in notes:
        d.text((pad, y), note, font=font(18), fill=INK)
        y += 34
    img.save(OUT / name, optimize=True)


def chart() -> None:
    width, height = 900, 560
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 78], fill=ACCENT)
    d.text(
        (30, 22),
        "Brightwell Appliances - Online Sales by Quarter",
        font=font(28, True),
        fill="white",
    )
    d.text((30, 92), "Units sold (thousands), last year", font=font(18), fill=INK)
    base, top, left = 450, 140, 110
    d.line([left, base, width - 60, base], fill=INK, width=2)
    d.line([left, top, left, base], fill=INK, width=2)
    for value in (20, 40, 60, 80):
        y = base - (base - top) * value / 80
        d.line([left, y, width - 60, y], fill=GRID, width=1)
        d.text((left - 45, y - 10), str(value), font=font(18), fill=INK)
    for i, (label, value) in enumerate(
        [("Q1", 42), ("Q2", 58), ("Q3", 51), ("Q4", 76)]
    ):
        x = left + 50 + i * 175
        y = base - (base - top) * value / 80
        d.rectangle([x, y, x + 100, base], fill=ACCENT)
        d.text((x + 30, y - 28), str(value), font=font(20, True), fill=INK)
        d.text((x + 35, base + 10), label, font=font(20, True), fill=INK)
    d.text(
        (30, 500),
        "Q4 includes the holiday promotion launched on November 15.",
        font=font(18),
        fill=INK,
    )
    img.save(OUT / "exam3_sales_chart.png", optimize=True)


def form() -> None:
    width, height = 900, 600
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 78], fill=ACCENT)
    d.text(
        (30, 22),
        "Northgate Business Institute - Workshop Registration",
        font=font(26, True),
        fill="white",
    )
    lines = [
        ("Name:", "Daniela Ortiz"),
        ("Company:", "Fernhill Logistics"),
        ("E-mail:", "d.ortiz@fernhill-logistics.com"),
    ]
    y = 105
    for label, value in lines:
        d.text((40, y), label, font=font(20, True), fill=INK)
        d.text((200, y), value, font=font(20), fill=INK)
        y += 42
    d.text((40, y + 8), "Workshops (please check):", font=font(20, True), fill=INK)
    y += 50
    for checked, text in [
        (True, "Negotiation Skills - Tuesday, May 6"),
        (False, "Project Budgeting - Tuesday, May 13"),
        (True, "Leading Remote Teams - Tuesday, May 20"),
    ]:
        d.rectangle([60, y + 2, 82, y + 24], outline=INK, width=2)
        if checked:
            d.line([63, y + 13, 70, y + 21], fill=ACCENT, width=4)
            d.line([70, y + 21, 80, y + 4], fill=ACCENT, width=4)
        d.text((100, y), text, font=font(20), fill=INK)
        y += 40
    y += 10
    d.text((40, y), "Payment:", font=font(20, True), fill=INK)
    d.text(
        (200, y),
        "Invoice to company   |   Fee: 2 x $150 = $300",
        font=font(20),
        fill=INK,
    )
    y += 50
    d.text((40, y), "Comments:", font=font(20, True), fill=INK)
    d.text(
        (200, y),
        "I may need to leave the May 20 session one hour early.",
        font=font(20),
        fill=INK,
    )
    img.save(OUT / "exam5_registration_form.png", optimize=True)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    table(
        "exam1_room_rates.png",
        "Riverside Conference Center - Meeting Room Rates",
        ["Room", "Seats", "Half day", "Full day"],
        [
            ["Willow Room", "12", "$180", "$300"],
            ["Maple Room", "30", "$320", "$550"],
            ["Cedar Hall", "80", "$650", "$1,100"],
            ["Grand Ballroom", "250", "not offered", "$2,800"],
        ],
        [300, 140, 200, 200],
        [
            "* A projector and Wi-Fi are included in every room.",
            "* Catering must be ordered at least five business days in advance.",
            "* Registered nonprofit organizations receive a 10% discount.",
        ],
    )
    table(
        "exam2_ferry_timetable.png",
        "Harbor Line Ferry - Weekday Timetable (from June 1)",
        ["Leaves Port Ellis", "Arrives Kestrel Island", "Arrives Dunmore Bay"],
        [
            ["6:45 A.M.", "7:30 A.M.", "8:15 A.M."],
            ["9:00 A.M.", "9:45 A.M.", "10:30 A.M."],
            ["12:15 P.M.", "1:00 P.M.", "1:45 P.M."],
            ["3:30 P.M.", "4:15 P.M.", "(ends at Kestrel Island)"],
            ["6:00 P.M.", "6:45 P.M.", "7:30 P.M."],
        ],
        [260, 300, 300],
        [
            "* Bicycles are allowed on every sailing except the 6:45 A.M. ferry.",
            "* The weekend timetable is available at the ticket office.",
            "* Tickets can be bought on board (cash only).",
        ],
    )
    table(
        "exam4_building_directory.png",
        "Lakeview Tower - Building Directory",
        ["Floor", "Tenant"],
        [
            ["1", "Lobby, Cafe Novo, Security Desk"],
            ["2", "Orchid Dental Clinic"],
            ["3", "Pemberton & Hale Law Offices"],
            ["4", "Vantage Marketing Group"],
            ["5", "Vantage Marketing Group - Design Studio"],
            ["6", "Lakeview Tower Management Office"],
        ],
        [120, 640],
        [
            "* All visitors must register at the Security Desk.",
            "* Floors 5 and 6 can be reached by Elevator B only.",
        ],
    )
    chart()
    form()


if __name__ == "__main__":
    main()
