"""Draw the animation of a typical year near the top of the README:  python draw_snow_to_power.py

Run it after python build.py. It reads the database and writes figures/snow_to_power.svg, with
the numbers behind it in figures/snow_to_power_daily.csv (snow and river, each day) and
figures/snow_to_power_monthly.csv (hydropower, each month).

The picture follows a typical year in Niigata from October to September, so it reads left to
right: the snow piles up and melts, the river swells, and the hydro plants make the most power.
- Snow on the ground: each day, the average of Niigata's 6 weather stations. Then, for each day
  of the year, the median over the comparison period's winters, smoothed over 7 days.
- River flow: the Uono River at Horinouchi. For each day of the year, the median over the water
  years (October to September) from October 1989 to the last one in the data, smoothed over 7 days.
- Hydropower: all of Niigata's hydro generation, pumped storage included. For each calendar
  month, the median over every month in the database.

The SVG animates itself with CSS, which GitHub plays in the README: a line sweeps through the
year 3 times, then the picture stays on its last frame. Readers who have turned animations off,
and programs that can't play them, see that last frame straight away.
"""
import sys
from xml.sax.saxutils import escape

import duckdb
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath

from build import COMMON_SEASONS, DATA, DATABASE, ROOT
from pipeline.seasons import SNOW_COVER_CM, USABLE_QUALITY

SVG = ROOT / "figures" / "snow_to_power.svg"
DAILY_CSV = ROOT / "figures" / "snow_to_power_daily.csv"
MONTHLY_CSV = ROOT / "figures" / "snow_to_power_monthly.csv"
TITLE = "Winter’s snow becomes spring’s hydropower"
HORINOUCHI = "304031284403110"
STATIONS_IN = "新潟"         # Niigata, as JMA writes it
GENERATION_IN = "新潟県"     # and as the energy agency writes it
MIN_STATIONS = 4  # a day's average needs at least this many stations

# The days of a water year, October 1 to September 30, as month-day labels. February 29 is left out.
DAYS = pd.Index(pd.date_range("2001-10-01", "2002-09-30").strftime("%m-%d"), name="day")
MONTHS = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]
MONTH_NAMES = ["October", "November", "December", "January", "February", "March", "April", "May",
               "June", "July", "August", "September"]
STARTS = [i for i, day in enumerate(DAYS) if day.endswith("-01")]  # where each month starts in DAYS
ENDS = STARTS[1:] + [len(DAYS)]

# The timing. Seconds for each month, October first: December to May, where the story is, play
# slower. After the year, the last frame stays for HOLD seconds, then the data fades out over
# FADE seconds and the next play starts. The last of the PLAYS doesn't fade, and stays.
MONTH_SECONDS = [0.8, 0.8, 2.0, 2.0, 2.0, 2.0, 2.0, 1.8, 0.8, 0.8, 0.8, 0.8]
HOLD, FADE, PLAYS = 5.0, 0.5, 3
YEAR = sum(MONTH_SECONDS)
CYCLE = YEAR + HOLD + FADE

# The layout, in pixels.
WIDTH, MARGIN = 900, 24
X0, X1 = 56, 876  # where the year starts and ends
INK, INK_2, INK_3 = "#13213c", "#48566c", "#5e6a7a"
GRID, BASELINE, MONTH_LINE = "#d5dfe9", "#b9c6d2", "#edf2f7"
# Light and mid blue for the snow and the river, amber for the power. The dataviz skill's colour
# checker passes all three together. The light blue is pale against white, so each chart has its
# title and the peaks have labels.
SNOW, RIVER, POWER = "#84b9f3", "#257de0", "#bf7b1f"
FONTS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
HALO = "stroke:#fff;stroke-width:4px;stroke-linejoin:round;paint-order:stroke"  # a white outline behind text
ROWS = {"snow": (160, 100), "flow": (300, 100), "power": (440, 90)}  # each chart's top and height
NOTE_SIZE, NOTE_LINE = 11.5, 15


def water_year(dates: pd.Series) -> pd.Series:
    """October to September, named by the year it starts, like the winters: 1989 is October 1989
    to September 1990."""
    return dates.dt.year - (dates.dt.month < 10).astype(int)


def month_of(day: int) -> int:
    """Which month of the water year (0 is October) a day of DAYS falls in."""
    return int(np.searchsorted(STARTS, day, side="right")) - 1


def smooth7(values: pd.Series) -> pd.Series:
    """The mean of each day and the 3 days either side. The year wraps around, so October 1 is
    averaged with the end of September."""
    wrapped = pd.concat([values.iloc[-3:], values, values.iloc[:3]])
    return wrapped.rolling(7, center=True).mean().iloc[3:-3]


def typical_day(daily: pd.DataFrame) -> pd.Series:
    """For each day of the year, October 1 to September 30, the median value over the years in
    daily (date and value)."""
    day = daily["date"].dt.strftime("%m-%d")
    return daily.groupby(day)["value"].median().reindex(DAYS)


def station_average(daily: pd.DataFrame, first: int, last: int, min_stations: int = MIN_STATIONS) -> pd.DataFrame:
    """The stations' average snow on the ground each day of water years first to last. daily:
    station_no, date, value and quality. Only usable values count.

    Before a station's first usable value in a water year and after its last, it counts as 0 cm:
    JMA starts measuring before the first snow and stops once the ground is bare. Days missing in
    between stay missing, and so does a whole year without a value. A day needs at least
    min_stations stations. Returns date and value."""
    usable = daily[daily["quality"].isin(USABLE_QUALITY) & daily["value"].notna()]
    usable = usable[water_year(usable["date"]).between(first, last)]
    days = pd.date_range(f"{first}-10-01", f"{last + 1}-09-30")
    grid = usable.pivot(index="date", columns="station_no", values="value").reindex(days)
    year = pd.Series(water_year(pd.Series(days)).to_numpy(), index=grid.index)
    seen = grid.notna().astype(int)
    started = seen.groupby(year).cummax().astype(bool)
    ended = seen.iloc[::-1].groupby(year.iloc[::-1]).cummax().iloc[::-1].astype(bool)
    reported = seen.groupby(year).transform("max").astype(bool)
    grid = grid.where((started & ended) | ~reported, 0.0)
    value = grid.mean(axis=1).where(grid.notna().sum(axis=1) >= min_stations)
    return pd.DataFrame({"date": days, "value": value.to_numpy()})


def typical_flow(flow: pd.DataFrame, first: int) -> tuple[pd.Series, int]:
    """flow: date and flow_m3s at one gauge. For each day of the year, the median over the water
    years from first to the last one that the data reaches the end of, and that last year."""
    last = int(water_year(pd.Series([flow["date"].max() + pd.Timedelta(days=1)])).iloc[0]) - 1
    chosen = flow[water_year(flow["date"]).between(first, last)]
    return typical_day(chosen.rename(columns={"flow_m3s": "value"})), last


def typical_month(generation: pd.DataFrame) -> pd.DataFrame:
    """generation: month (its first day) and mwh. For each calendar month, October first: the
    median in GWh, and how many months it's the median of."""
    month = generation["month"].dt.month.rename("month")
    gwh = generation["mwh"] / 1000
    return pd.DataFrame({"gwh": gwh.groupby(month).median(), "months": gwh.groupby(month).count()}).reindex(MONTHS)


def problems_with_the_words(snow: pd.Series, flow: pd.Series, hydro: pd.DataFrame) -> list[str]:
    """The captions describe the typical year. Anything they say that the numbers no longer show."""
    if snow.isna().any() or flow.isna().any() or hydro["gwh"].isna().any():
        return ["some days or months of the typical year have no value"]
    problems = []
    if month_of(int(snow.argmax())) not in (3, 4, 5):
        problems.append("the snow is no longer deepest in January, February or March")
    if month_of(int(flow.argmax())) not in (5, 6, 7):
        problems.append("the river no longer peaks in March, April or May")
    if set(np.argsort(hydro["gwh"].to_numpy())[-2:].tolist()) != {6, 7}:
        problems.append("April and May are no longer the two biggest months for hydropower")
    if (snow.iloc[STARTS[8]:] >= SNOW_COVER_CM).any() or snow.iloc[0] >= SNOW_COVER_CM:
        problems.append("there is snow on the ground in summer or on October 1")
    return problems


# ---- The words ---------------------------------------------------------------------------------

def day_label(day: int) -> str:
    """21 Feb, for a day of DAYS."""
    return f"{int(DAYS[day][3:])} {MONTH_NAMES[month_of(day)][:3]}"


def part_of_month(day: int) -> str:
    """early, mid or late, and the month: late February."""
    date = int(DAYS[day][3:])
    part = "early" if date <= 10 else "mid" if date <= 20 else "late"
    return f"{part} {MONTH_NAMES[month_of(day)]}"


def words_for(snow: pd.Series, flow: pd.Series, hydro: pd.DataFrame, about: dict) -> dict:
    """Every text in the picture. about: stations (how many), river, gauge, winters (first and
    last), flow_years (first and last), hydro_months (the first and last, as dates) and accessed
    (when the river data was downloaded, as a date)."""
    snow_peak, flow_peak, flow_low = int(snow.argmax()), int(flow.argmax()), int(flow.argmin())
    covered = np.flatnonzero(snow.to_numpy() >= SNOW_COVER_CM)
    gwh = hydro["gwh"].to_numpy()
    power_peak, power_low = int(gwh.argmax()), int(gwh.argmin())
    (w0, w1), (f0, f1) = about["winters"], about["flow_years"]
    h0, h1, accessed = about["hydro_months"][0], about["hydro_months"][1], about["accessed"]
    return {
        "title": TITLE,
        "subtitle": "A typical year in Niigata: snow on the ground, a snow-fed river, and the prefecture’s hydropower",
        "units": [f"cm, average of {about['stations']} weather stations",
                  f"m³/s, the {about['river']} River at {about['gauge']}",
                  "GWh a month, all of Niigata"],
        # (the day each caption starts, its words)
        "captions": [(0, "Autumn: no snow on the ground yet"),
                     (int(covered[0]), "Winter: the snow piles up and holds its water until spring"),
                     (snow_peak + 1, f"From {part_of_month(snow_peak + 1)}: the snow melts, and the river rises"),
                     (STARTS[6], "April and May: meltwater fills the river, and hydropower peaks"),
                     (STARTS[8], "Summer: the snow is gone, and the river falls back")],
        "final": (f"Snow peaks in {MONTH_NAMES[month_of(snow_peak)]}, the river in "
                  f"{MONTH_NAMES[month_of(flow_peak)]}, and hydropower in April and May"),
        "peaks": [f"Deepest, {day_label(snow_peak)}: {snow.iloc[snow_peak]:.0f} cm",
                  f"Highest, {day_label(flow_peak)}: {flow.iloc[flow_peak]:.0f} m³/s",
                  f"Most in {MONTH_NAMES[power_peak]}: {gwh[power_peak]:,.0f} GWh"],
        "notes": [
            f"A typical year: for each day, the median of winters {w0}–{str(w0 + 1)[2:]} to {w1}–{str(w1 + 1)[2:]} "
            f"(snow) and of October {f0} to September {f1 + 1} (river), smoothed over 7 days; for each "
            f"month, the median of {h0:%B %Y} to {h1:%B %Y} (hydropower, pumped storage included).",
            f"The weather stations are in valleys, where the snow has gone by {part_of_month(int(covered[-1]))}; "
            "the river peaks then, fed by snow melting higher up.",
            "Calculated by the author from data by the Japan Meteorological Agency, MLIT’s Water Information "
            f"System (www1.river.go.jp, accessed {accessed.day} {accessed:%B %Y}) and the Agency for Natural "
            "Resources and Energy."],
        "description": (
            f"An animation of a typical year in Niigata, October to September. Snow on the ground at "
            f"{about['stations']} weather stations builds from {part_of_month(int(covered[0]))} to "
            f"{snow.iloc[snow_peak]:.0f} cm on {day_label(snow_peak)} and is gone by {part_of_month(int(covered[-1]))}. "
            f"The {about['river']} River at {about['gauge']} peaks at {flow.iloc[flow_peak]:.0f} m³/s on "
            f"{day_label(flow_peak)} as the snow melts, {flow.iloc[flow_peak] / flow.iloc[flow_low]:.1f} times its "
            f"lowest, in {MONTH_NAMES[month_of(flow_low)]}. Niigata’s hydropower is highest in April "
            f"({gwh[6]:,.0f} GWh) and May ({gwh[7]:,.0f} GWh), against {gwh[power_low]:,.0f} GWh in "
            f"{MONTH_NAMES[power_low]}."),
    }


# ---- Measuring text ----------------------------------------------------------------------------
# The picture's text uses the reader's own font. DejaVu Sans, which Linux computers often fall
# back on, is wider than most, so text that fits in DejaVu Sans fits in the others too.
_PATHS = TextToPath()


def text_width(s: str, size: float, bold: bool = False) -> float:
    prop = FontProperties(family="DejaVu Sans", weight="bold" if bold else "normal", size=size)
    return _PATHS.get_text_width_height_descent(s, prop, ismath=False)[0]


def fit(texts: list[str], size: float, smallest: float, width: float, bold: bool = False) -> float:
    """The largest font size from size down to smallest, in quarter steps, at which all the texts fit."""
    while any(text_width(t, size, bold) > width for t in texts):
        size -= 0.25
        if size < smallest:
            raise ValueError(f"Too long for the picture, shorten it: {max(texts, key=len)}")
    return size


def wrap(paragraph: str, size: float, width: float) -> list[str]:
    """The paragraph in lines that fit width, as even in length as they can be, so no line ends
    up with a word or two on its own."""
    def fill(room: float) -> list[str]:
        lines, line = [], ""
        for word in paragraph.split():
            longer = f"{line} {word}".strip()
            if line and text_width(longer, size) > room:
                lines.append(line)
                line = word
            else:
                line = longer
        return lines + [line]

    lines = fill(width)
    narrow, wide = 0.0, width  # find the narrowest width that needs no more lines
    for _ in range(25):
        middle = (narrow + wide) / 2
        narrow, wide = (narrow, middle) if len(fill(middle)) <= len(lines) else (middle, wide)
    return fill(wide)


# ---- The animation -----------------------------------------------------------------------------

def play_time(day: float) -> float:
    """Seconds into a play when the sweep reaches this point of the year: 0 is the start of
    October 1, 365 the end of September 30."""
    m = min(11, int(np.searchsorted(STARTS, day, side="right")) - 1)
    return sum(MONTH_SECONDS[:m]) + (day - STARTS[m]) / (ENDS[m] - STARTS[m]) * MONTH_SECONDS[m]


def x_at(day: float) -> float:
    return X0 + day / len(DAYS) * (X1 - X0)


def pct(seconds: float) -> str:
    return f"{100 * seconds / CYCLE:.3f}".rstrip("0").rstrip(".") + "%"


def num(v: float) -> str:
    """A number for the SVG, to 0.1 px."""
    s = f"{v:.1f}"
    return "0" if s in ("0.0", "-0.0") else s.removesuffix(".0")


def keyframes(name: str, tracks: dict[str, list[tuple[float, str]]]) -> str:
    """A CSS @keyframes rule. tracks: for each property, (seconds into the cycle, value) pairs from
    0 to CYCLE. The browser moves in a straight line from each value to the next."""
    at: dict[str, list[str]] = {}
    for prop, frames in tracks.items():
        assert frames[0][0] == 0 and abs(frames[-1][0] - CYCLE) < 1e-9, name
        for t, value in frames:
            at.setdefault(pct(t), []).append(f"{prop}:{value}")
    steps = sorted(at.items(), key=lambda item: float(item[0][:-1]))
    return f"@keyframes {name}{{" + "".join(f"{p}{{{';'.join(d)}}}" for p, d in steps) + "}"


def shown(start: float, end: float | None = None, fade_in: float = 0.25, fade_out: float = 0.25) -> list[tuple[float, str]]:
    """Opacity over one cycle: shown from start to end seconds, fading in and out, hidden
    otherwise. end None: shown to the end of the cycle. start 0 with fade_in 0: shown at once."""
    frames = [(0.0, "0")] if start > 0 else []
    frames += [(start, "0"), (start + fade_in, "1")] if fade_in else [(start, "1")]
    frames += [(CYCLE, "1")] if end is None else [(end - fade_out, "1"), (end, "0"), (CYCLE, "0")]
    return frames


def moves(points: list[tuple[float, float]], axis: str) -> list[tuple[float, str]]:
    """(seconds, offset) pairs as translateX or translateY values, held to the end of the cycle."""
    if points[-1][0] < CYCLE:
        points = points + [(CYCLE, points[-1][1])]
    return [(t, f"translate{axis}({num(v)}px)") for t, v in points]


def clamp_track(points: list[tuple[float, float]], low: float, high: float) -> list[tuple[float, float]]:
    """The same moves, kept between low and high: where a straight stretch crosses a limit, it stops there."""
    out = []
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        out.append((t0, min(high, max(low, v0))))
        for limit in (low, high):
            if (v0 - limit) * (v1 - limit) < 0:
                out.append((t0 + (limit - v0) / (v1 - v0) * (t1 - t0), limit))
    return sorted(out + [(points[-1][0], min(high, max(low, points[-1][1])))])


def el(name: str, inner: str | None = None, **attrs) -> str:
    """An SVG element. Attribute names use _ for -, and a trailing _ for words Python keeps (class_)."""
    parts = [name]
    for key, value in attrs.items():
        if value is None:
            continue
        value = num(value) if isinstance(value, float) else str(value)
        parts.append(f'{key.rstrip("_").replace("_", "-")}="{escape(value, {chr(34): "&quot;"})}"')
    head = "<" + " ".join(parts)
    return head + "/>" if inner is None else f"{head}>{inner}</{name}>"


def text(x: float, y: float, s: str, **attrs) -> str:
    return el("text", escape(s), x=x, y=y, **attrs)


def picture(snow: pd.Series, flow: pd.Series, hydro: pd.DataFrame, words: dict) -> str:
    """The animated SVG. snow and flow: one value for each day of DAYS; hydro: gwh for each month
    of MONTHS; words: from words_for."""
    css, animated, body = [], [], []

    def animate(name: str, tracks: dict, plays: int = PLAYS) -> str:
        css.append(keyframes(name, tracks))
        animated.append(f".{name}{{animation:{name} {CYCLE:g}s linear {plays}}}")
        return name

    def axis_top(peak: float) -> float:
        """The smallest of 1, 2, 4 or 5 times a power of 10 that leaves some room above the peak."""
        scale = 10 ** np.floor(np.log10(peak))
        return next(m * scale for m in (1, 2, 4, 5, 10) if m * scale >= peak * 1.05)

    values = {"snow": snow.to_numpy(), "flow": flow.to_numpy(), "power": hydro["gwh"].to_numpy()}
    tops = {key: axis_top(v.max()) for key, v in values.items()}

    def y_of(key: str, v: float) -> float:
        top, height = ROWS[key]
        return top + height - v / tops[key] * height

    def value_at(key: str, day: float) -> float:
        """The value under the sweep: the days' values sit at the middle of each day."""
        return float(np.interp(day - 0.5, np.arange(len(DAYS)), values[key]))

    # Text sizes that fit even in a wide font.
    room = WIDTH - 2 * MARGIN
    title_size = fit([words["title"]], 22, 18, room, bold=True)
    subtitle_size = fit([words["subtitle"]], 14, 12, room)
    caption_size = fit([c for _, c in words["captions"]] + [words["final"]], 17, 14, room, bold=True)
    notes = [line for paragraph in words["notes"] for line in wrap(paragraph, NOTE_SIZE, room)]
    notes_top = 580
    height = notes_top + NOTE_LINE * (len(notes) - 1) + 14

    body.append(el("rect", width=WIDTH, height=height, fill="#fff"))
    body.append(text(MARGIN, 32, words["title"], class_="title"))
    body.append(text(MARGIN, 56, words["subtitle"], class_="subtitle"))

    # What doesn't move: month lines, gridlines and their values, month names, and the charts'
    # titles, which go on top of the sweeping line later.
    first_top, last_bottom = ROWS["snow"][0], ROWS["power"][0] + ROWS["power"][1]
    for start in STARTS[1:]:
        body.append(el("line", x1=x_at(start), x2=x_at(start), y1=first_top, y2=last_bottom, stroke=MONTH_LINE))
    titles = []
    for (key, (top, h)), title, unit in zip(ROWS.items(), ["Snow on the ground", "River flow", "Hydropower"], words["units"]):
        if text_width(title, 14, True) + 8 + text_width(unit, 14) > X1 - X0:
            raise ValueError(f"Too long for the picture, shorten it: {unit}")
        titles.append(el("text", escape(title) + el("tspan", escape(unit), dx=8, class_="unit"), x=X0, y=top - 10, class_="row"))
        for v in (tops[key] / 2, tops[key]):
            body.append(el("line", x1=X0, x2=X1, y1=y_of(key, v), y2=y_of(key, v), stroke=GRID))
            body.append(text(X0 - 8, y_of(key, v) + 4, f"{v:,.0f}", class_="tick"))
        body.append(text(X0 - 8, top + h + 4, "0", class_="tick"))
    for m, (start, end) in enumerate(zip(STARTS, ENDS)):
        body.append(text((x_at(start) + x_at(end)) / 2, 552, MONTH_NAMES[m][:3], class_="month"))

    # The sweep: a line moving through the year, at each month's start, then staying at the end.
    sweep = [(play_time(d), x_at(d)) for d in STARTS + [len(DAYS)]]
    sweep_from_start = [(t, x - X0) for t, x in sweep]
    shift = sweep_from_start[-1][1]

    # The snow and the river, uncovered as the line passes. The outer group moves right with the
    # line, taking its clip (a window ending just right of the line) with it; the inner group moves
    # back by the same amount, so the data itself stays put. Without animation both rest at the
    # end of the year, with everything uncovered.
    data = []
    for key, colour, opacity in (("snow", SNOW, 0.35), ("flow", RIVER, 0.12)):
        points = " L".join(f"{num(x_at(i + 0.5))},{num(y_of(key, v))}" for i, v in enumerate(values[key]))
        bottom = num(ROWS[key][0] + ROWS[key][1])
        data.append(el("path", d=f"M{X0},{bottom} L{points} L{X1},{bottom} Z", fill=colour, fill_opacity=opacity))
        data.append(el("path", d=f"M{points}", fill="none", stroke=colour, stroke_width=2, stroke_linejoin="round"))
    uncover = animate("uncover", {"transform": moves(sweep_from_start, "X")})
    cover = animate("cover", {"transform": moves([(t, -x) for t, x in sweep_from_start], "X")})
    clip_top = first_top - 10
    defs = [el("clipPath", el("rect", x=X0 - 20 - (X1 - X0), y=clip_top, width=(X1 - X0) + 26,
                              height=ROWS["flow"][0] + ROWS["flow"][1] + 2 - clip_top), id="window")]
    revealed = el("g", el("g", "".join(data), class_=cover, transform=f"translate({num(-shift)} 0)"),
                  class_=uncover, clip_path="url(#window)", transform=f"translate({num(shift)} 0)")

    # Each month's bar rises through its month, so it's complete when the month is.
    p_top, p_height = ROWS["power"]
    p_bottom = p_top + p_height
    defs.append(el("clipPath", el("rect", x=X0 - 2, y=p_top - 2, width=X1 - X0 + 4, height=p_height + 2), id="bars"))
    bars = []
    for k, gwh in enumerate(values["power"]):
        h = gwh / tops["power"] * p_height
        name = animate(f"bar{k}", {"transform": moves(
            sorted({play_time(0): h, play_time(STARTS[k]): h, play_time(ENDS[k]): 0.0}.items()), "Y")})
        x = x_at(STARTS[k]) + 1
        bars.append(el("rect", x=x, y=p_bottom - h, width=x_at(ENDS[k]) - 1 - x, height=h + 4, rx=4,
                       fill=POWER, class_=name))
    fade = "fade"
    animate(fade, {"opacity": [(0.0, "1"), (CYCLE - FADE, "1"), (CYCLE, "0")]}, plays=PLAYS - 1)
    body.append(el("g", revealed + el("g", "".join(bars), clip_path="url(#bars)"), class_=fade))
    for top, h in ROWS.values():
        body.append(el("line", x1=X0, x2=X1, y1=top + h, y2=top + h, stroke=BASELINE))

    # The line itself, with a dot on the snow and on the river.
    samples = sorted(set(range(0, len(DAYS) + 1, 2)) | set(STARTS) | {len(DAYS)})
    dots = ""
    for key, colour in (("snow", SNOW), ("flow", RIVER)):
        name = animate(f"dot_{key}", {"transform": moves([(play_time(d), y_of(key, value_at(key, d))) for d in samples], "Y")})
        dots += el("circle", cx=X0, cy=0, r=5, fill=colour, stroke="#fff", stroke_width=2, class_=name)
    visible = shown(0.0, YEAR + 0.3, fade_in=0.15, fade_out=0.3)
    line = el("line", x1=X0, x2=X0, y1=126, y2=last_bottom, stroke=INK, stroke_opacity=0.55, stroke_width=1.5)
    body.append(el("g", line + dots, class_=animate("sweep", {"transform": moves(sweep_from_start, "X"), "opacity": visible}),
                   opacity=0))
    body += titles

    # Peak labels, added as the line reaches each peak. Like the charts' titles, they have a white
    # outline, which keeps the line from running through the letters.
    labels = []
    snow_peak, flow_peak, power_peak = (int(values[k].argmax()) for k in ("snow", "flow", "power"))
    for key, day, colour, label in (("snow", snow_peak, SNOW, words["peaks"][0]), ("flow", flow_peak, RIVER, words["peaks"][1])):
        x, y = x_at(day + 0.5), y_of(key, values[key][day])
        if x + 9 + text_width(label, 12.5) > WIDTH - 4:
            raise ValueError(f"Too long for the picture, shorten it: {label}")
        name = animate(f"peak_{key}", {"opacity": shown(play_time(day + 0.5), fade_in=0.3)})
        labels.append(el("g", el("circle", cx=x, cy=y, r=4, fill=colour, stroke="#fff", stroke_width=2)
                         + text(x + 9, y - 7, label, class_="peak"), class_=name))
    name = animate("peak_power", {"opacity": shown(play_time(ENDS[power_peak]), fade_in=0.3)})
    labels.append(text((x_at(STARTS[power_peak]) + x_at(ENDS[power_peak])) / 2,
                       y_of("power", values["power"][power_peak]) - 6, words["peaks"][2],
                       class_=f"peak {name}", text_anchor="middle"))
    labels.append(text(MARGIN, 90, words["final"], class_=f"caption {animate('final', {'opacity': shown(YEAR, fade_in=0.3)})}"))
    body.append(el("g", "".join(labels), class_=fade))

    # The captions while the year plays, each until the next one starts.
    starts = [play_time(day) for day, _ in words["captions"]] + [YEAR]
    for k, (_, caption) in enumerate(words["captions"]):
        name = animate(f"caption{k}", {"opacity": shown(starts[k], starts[k + 1])})
        body.append(text(MARGIN, 90, caption, class_=f"caption {name}", opacity=0))

    # The month, on a tab at the top of the line.
    tab = [el("rect", x=-25, y=104, width=50, height=22, rx=4, fill=INK)]
    for m in range(12):
        start, end = play_time(STARTS[m]), play_time(ENDS[m])
        frames = shown(start, None if m == 11 else end, fade_in=0.0 if m == 0 else 0.08, fade_out=0.08)
        tab.append(text(0, 119.5, MONTH_NAMES[m][:3], class_=animate(f"month{m}", {"opacity": frames}), opacity=0))
    track = clamp_track(sweep, 25 + 4, WIDTH - 25 - 4)
    body.append(el("g", "".join(tab), class_=animate("tab", {"transform": moves(track, "X"), "opacity": visible}),
                   opacity=0))

    for i, line in enumerate(notes):
        body.append(text(MARGIN, notes_top + NOTE_LINE * i, line, class_="note"))

    style = "\n".join([
        f"text{{font-family:{FONTS}}}",
        f".title{{font-size:{title_size:g}px;font-weight:700;fill:{INK}}}",
        f".subtitle{{font-size:{subtitle_size:g}px;fill:{INK_3}}}",
        f".caption{{font-size:{caption_size:g}px;font-weight:600;fill:{INK}}}",
        f".row{{font-size:14px;font-weight:600;fill:{INK};{HALO}}}",
        f".unit{{font-weight:400;fill:{INK_3}}}",
        f".tick{{font-size:11px;fill:{INK_3};text-anchor:end}}",
        f".month{{font-size:12px;fill:{INK_3};text-anchor:middle}}",
        ".tab text{font-size:12px;font-weight:600;fill:#fff;text-anchor:middle}",
        f".peak{{font-size:12.5px;fill:{INK_2};{HALO}}}",
        f".note{{font-size:{NOTE_SIZE:g}px;fill:{INK_3}}}",
        *css,
        "@media (prefers-reduced-motion:no-preference){",
        *animated,
        "}",
    ])
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
        'role="img" aria-labelledby="title desc">',
        el("title", escape(words["title"]), id="title"),
        el("desc", escape(words["description"]), id="desc"),
        el("style", "\n" + style + "\n"),
        el("defs", "".join(defs)),
        *body,
        "</svg>",
        "",
    ])


def write_csvs(snow: pd.Series, flow: pd.Series, hydro: pd.DataFrame) -> None:
    """The numbers behind the picture: each day's snow and river flow, and each month's hydropower."""
    daily = pd.DataFrame({"snow on the ground (cm)": snow.round(1), "river flow (m3/s)": flow.round(1)}, index=DAYS)
    daily.to_csv(DAILY_CSV, lineterminator="\n", encoding="utf-8")
    monthly = pd.DataFrame({"month": MONTH_NAMES, "hydropower (GWh)": hydro["gwh"].round(1).to_numpy(),
                            "months counted": hydro["months"].to_numpy()})
    monthly.to_csv(MONTHLY_CSV, index=False, lineterminator="\n", encoding="utf-8")


def main() -> int:
    if not DATABASE.exists():
        print("There's no database yet. Run python build.py first.")
        return 1
    first, last = COMMON_SEASONS
    with duckdb.connect(str(DATABASE), read_only=True) as con:
        daily = con.execute("""
            SELECT j.station_no, j.date, j.value, j.quality
            FROM jma_daily j JOIN stations s USING (station_no)
            WHERE j.element = 'snow_depth_cm' AND s.prefecture = ?""", [STATIONS_IN]).df()
        gauge, river, raw_file = con.execute(
            "SELECT name_en, river_en, raw_file FROM gauges WHERE gauge_id = ?", [HORINOUCHI]).fetchone()
        flow = con.execute("SELECT date, flow_m3s FROM river_daily WHERE gauge_id = ? AND flow_m3s IS NOT NULL",
                           [HORINOUCHI]).df()
        generation = con.execute("""
            SELECT month, mwh FROM generation_monthly WHERE prefecture = ? AND source = 'hydro'""",
                                 [GENERATION_IN]).df()
    for table in (daily, flow, generation):
        for column in ("date", "month"):
            if column in table:
                table[column] = pd.to_datetime(table[column])

    snow_by_day = typical_day(station_average(daily, first, last))
    snow = smooth7(snow_by_day)
    flow_by_day, flow_last = typical_flow(flow, first)
    flow_smooth = smooth7(flow_by_day)
    hydro = typical_month(generation)
    problems = problems_with_the_words(snow, flow_smooth, hydro)
    if problems:
        print("Stopped. The captions no longer match the numbers:", *problems, sep="\n  ")
        print("Rewrite the captions in words_for first.")
        return 1

    manifest = pd.read_csv(DATA / "manifest.csv")
    accessed = pd.Timestamp(manifest.loc[manifest["path"] == raw_file, "downloaded_on"].iloc[0])
    about = {"stations": daily["station_no"].nunique(), "river": river, "gauge": gauge,
             "winters": (first, last), "flow_years": (first, flow_last),
             "hydro_months": (generation["month"].min(), generation["month"].max()), "accessed": accessed}
    words = words_for(snow, flow_smooth, hydro, about)
    SVG.write_text(picture(snow, flow_smooth, hydro, words), encoding="utf-8", newline="\n")
    write_csvs(snow, flow_smooth, hydro)

    covered = np.flatnonzero(snow.to_numpy() >= SNOW_COVER_CM)
    print(f"Wrote {SVG.relative_to(ROOT).as_posix()}, {DAILY_CSV.relative_to(ROOT).as_posix()} and "
          f"{MONTHLY_CSV.relative_to(ROOT).as_posix()}.")
    print(f"Snow: from {day_label(int(covered[0]))} to {day_label(int(covered[-1]))}, deepest "
          f"{snow.max():.1f} cm on {day_label(int(snow.argmax()))}.")
    print(f"River ({flow_last - first + 1} water years): lowest {flow_smooth.min():.1f} m³/s on "
          f"{day_label(int(flow_smooth.argmin()))}, highest {flow_smooth.max():.1f} on {day_label(int(flow_smooth.argmax()))}.")
    print("Hydropower, GWh:", " ".join(f"{m[:3]}:{v:.1f}" for m, v in zip(MONTH_NAMES, hydro["gwh"])),
          f"({hydro['months'].min()} to {hydro['months'].max()} months each)")
    # A check on one choice: the peaks without the 7-day smoothing.
    print(f"Without the smoothing: snow deepest {snow_by_day.max():.1f} cm on {day_label(int(snow_by_day.argmax()))}, "
          f"river highest {flow_by_day.max():.1f} m³/s on {day_label(int(flow_by_day.argmax()))}.")
    print("Description:", words["description"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
