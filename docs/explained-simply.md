# The Shinano snow project, explained simply

This guide explains the whole project from the very beginning. You don't need to know anything about Japan, electricity, statistics or computers. Every special word is explained when it first comes up, and there's a word list at the end.

**What's in this guide**

1. The project in one minute
2. The place
3. Why there's so much snow, and why it matters
4. Electricity from water
5. The goal and the three questions
6. The data
7. How it's done, step by step
8. The results
9. How to read the charts
10. What the project can't tell you
11. The tools, and the plugins
12. Where to find each part
13. How to explain the project to someone else
14. Words to know

## 1. The project in one minute

- Snow is stored water. It piles up all winter and melts in spring.
- The meltwater fills the rivers, and moving river water can make electricity. Electricity made from moving water is called **hydropower**.
- This project looks at one region of Japan and asks three questions:
  1. Is the snow changing?
  2. Does a snowy winter mean more river water the next spring?
  3. Does it also mean more hydropower?
- The short answers:
  1. Yes. Snowfall has dropped by about 9% every 10 years since 1989.
  2. Yes, in Niigata, one of the two areas studied: there, a snowy winter very reliably means a bigger river in spring. In the other area, Nagano, it doesn't, probably because the weather stations there sit far below the snowy mountains and big dams hold the water back.
  3. Probably, in Niigata. But there are only 10 years of electricity figures, so this part is a first look.
- The picture at the top of the [README](../README.md), the snow stripes, shows the first answer at a glance. Below it, an animation follows a typical year: the snow piles up, melts into the river, and becomes hydropower. Section 9 explains how to read both.

## 2. The place

- **Japan** is a country made of islands in East Asia, in the Pacific Ocean, east of China and Korea. Its biggest island is called **Honshu**.
- Japan is divided into 47 **prefectures**, which are like states or provinces. This project is about two of them, in the middle of Honshu, northwest of Tokyo:
  - **Nagano:** inland and full of high mountains. It hosted the 1998 Winter Olympics.
  - **Niigata:** along the coast of the **Sea of Japan**, the sea between Japan and mainland Asia.
- The **Shinano River** is Japan's longest river, 367 km long. It starts in Nagano's mountains, where it's called the **Chikuma River**, flows north into Niigata, and ends in the Sea of Japan at Niigata City.
- A **river basin** is all the land whose rain and snow end up in the same river, like a giant funnel. The project covers the Shinano River's basin.
- **Upstream** means toward where a river starts, and **downstream** means toward the sea. A **tributary** is a smaller river that joins a bigger one. Two matter here: the **Uono River**, which joins in Niigata, and the **Sai River**, which joins in Nagano.

A rough sketch, not to scale, with the four river measuring points the project uses (marked `*`):

```
                     SEA OF JAPAN
                          ^
                          |  Niigata City
                          |
   NIIGATA                * Ojiya
                          |\
                          | \  Uono River
                          |  * Horinouchi
                          |   \
                          |    * Muikamachi
                          |
  - - - - - - - - - - - - | - - - - - - - - - - -  border
                          |
   NAGANO                 * Tategahana
                         /|
             Sai River  / |   In Nagano, the main river
     (big dams up it)  /  |   is called the Chikuma.
                          |
              mountains where the river starts
```

## 3. Why there's so much snow, and why it matters

- **Where the snow comes from.** In winter, freezing winds blow from Siberia, the huge cold region of northern Russia, across the Sea of Japan. The sea is warmer than the air, so the air picks up moisture, like steam rising from a hot bath. When the damp air hits Japan's mountains, it's pushed upward, cools down, and drops its moisture as snow.
- **How much.** Niigata's mountains are among the snowiest places in Japan. At the snowiest weather stations in this project, more than 11 metres of new snow falls in a typical winter. The pile on the ground never gets that tall, because snow packs down and some melts between storms, but it still reaches about 2.7 metres at its deepest.
- **Snow is like a savings account for water.** Rain runs into the rivers within days. Snow stays put until it melts. In spring the "savings" are paid out: the snow melts and the rivers rise. In Niigata, the rivers carry the most water in April, about twice their yearly average. In Nagano, the water is spread more evenly over spring and summer.

![How much water the rivers carry, and how much hydropower is made, in each month](../figures/seasonal_pattern.png)

How to read this chart: each bar is one month, from J (January) to D (December). The bar's height compares that month with the yearly average, which is the line at 100; 200 would mean twice the average. Blue bars are spring, March to May. The top row shows the four rivers, and the bottom row shows hydropower in each prefecture.

- **Why it matters.** Hydropower plants, farms and towns all depend on that spring water. If the climate warms, more of the winter's water may fall as rain instead of snow, and the snow may melt earlier. That would change when the water arrives, and how much electricity can be made from it.

## 4. Electricity from water

- **Electricity** is made in power plants. Some burn fuel such as gas or coal (called **thermal** power). Others use nuclear power, wind, sunlight (**solar**), or moving water (**hydropower**, or just **hydro**).
- **How hydropower works.** Water flows downhill through a pipe and spins a **turbine**, a wheel with blades, like a pinwheel in the wind. The turbine turns a **generator**, which makes electricity. More water means more electricity, up to what the plant can handle.
- **Dams.** Some plants have a **dam**, a wall across a river that holds back a lake called a **reservoir**. The water can be saved and used later. Other plants simply use the river as it flows past.
- **Pumped storage.** A special kind of hydro plant with two lakes, one high and one low. When there's spare electricity, it pumps water up to the high lake. When electricity is needed, it lets the water run back down through its turbines. It works like a giant battery, and it doesn't depend on snow. Japan's official figures count it as hydropower, so it's mixed into this project's numbers.
- **Measuring electricity.** Electricity is counted in **kilowatt-hours (kWh)**. Boiling a kettle once uses about 0.1 kWh. A **megawatt-hour (MWh)** is 1,000 kWh, and a **gigawatt-hour (GWh)** is a million kWh. Over the 10 springs in this project, Niigata's hydro plants made between about 2,100 and 2,500 GWh each spring (March to May).
- **Fiscal year.** Japan's government counts its year from April to March, and the electricity files are organised that way.

## 5. The goal and the three questions

**The goal:** find out whether the snow at the end of winter can tell you, weeks or months ahead, how much river water and hydropower the spring will bring, and whether that snow is changing.

That's split into three questions, called **stages**:

1. **Snow:** Is winter snow changing over the years?
2. **Rivers:** Does a snowy winter mean a bigger river the next spring? And is the snow melting earlier than it used to?
3. **Hydropower:** Does a snowy winter, or a big spring river, mean more hydropower that spring?

## 6. The data

All the numbers come from three Japanese government agencies. The project never invents or changes any of them.

**Weather, from the Japan Meteorological Agency (JMA),** Japan's national weather service:

- 15 **weather stations**, places with instruments that measure the weather. Most are automatic. 14 are in the basin and one, Hakuba, is just outside it. They range from 23 m above sea level (Nagaoka, on the lowland plain in Niigata) to 1,253 m (Sugadaira, on a mountain plateau in Nagano).
- Six measurements for every day from July 1980 to June 2026:
  - **temperature:** the day's average, highest and lowest, in °C;
  - **precipitation:** all the water that fell, rain plus melted snow, in mm. 1 mm means 1 litre of water on every square metre of ground;
  - **snowfall:** how much new snow fell, in cm;
  - **snow depth:** how deep the snow on the ground got that day, in cm, measured by a sensor.
- About 1.5 million numbers in all.

**Rivers, from the Ministry of Land, Infrastructure, Transport and Tourism (MLIT),** the government department that looks after Japan's rivers:

- 4 **river gauges**, which are measuring points on a river. A gauge measures how high the water is, and from that MLIT works out the **flow**: how much water passes each second.
- Flow is measured in **m³/s**, cubic metres per second. A cubic metre is a box 1 metre long, wide and tall, which holds 1,000 litres. So 200 m³/s means 200 of those boxes flowing past every second.
- Each day's average flow, from 1960 at the two oldest gauges (Horinouchi and Ojiya) to 2024.

**Electricity, from the Agency for Natural Resources and Energy,** the government office for energy:

- How much electricity each prefecture's power plants made each month, split by type (hydro, thermal, nuclear, wind, solar and so on).
- Every month from April 2016 to August 2026, in 11 Excel files, one per fiscal year. The older version of these figures, before April 2016, is organised by power company instead of by prefecture.

**How the files were downloaded.** Each website has rules, and the project follows them:

- The river website asks people not to download large amounts or use programs to download, and the electricity website blocks programs. So those files were downloaded by hand, by clicking in a web browser.
- The weather website asks people not to overdo automatic downloads. 3 weather files were downloaded by hand. The other 12 were downloaded by the AI assistant (see section 11), one station at a time, with 25-second pauses so as not to overload the site.

## 7. How it's done, step by step

Think of it like cooking. The downloaded files are the raw ingredients. The code is the recipe. The checks are taste tests along the way. The charts and results are the finished dish. And like a good recipe, anyone can follow it again and get exactly the same dish.

### Step 1: Keep the original files exactly as downloaded

- They're stored in a folder called `data/raw/` and never edited. If something in a file needs fixing, the fix happens in the code, never in the file.
- A list called `data/manifest.csv` records, for each file, where it came from, when it was downloaded, its size, and its **fingerprint**.
- The fingerprint, called a **checksum**, is a 64-character code worked out from every single character in the file. Change even one character and the code comes out completely different. So the fingerprint proves the file hasn't changed since it was downloaded.

### Step 2: Check the data automatically

- One command, `python build.py`, does everything from the raw files to the finished results, in about 8 seconds. (A **command** is an instruction typed into the computer; see section 11.)
- Before it uses a file, it checks it: the fingerprint matches, it's the right station, every day appears exactly once, the values are possible (no negative rain, no daily low warmer than the daily high), and the electricity figures add up to their totals.
- If anything is wrong, it stops and says what.
- These checks found real problems in the government files:
  - **A hidden station change.** In March 2008, the Nozawa Onsen weather station suddenly started reading colder and drier than its neighbours, after years of reading warmer and wetter. Probably the station moved or got new equipment, but the files don't say so. Comparing years before and after would mix up a real change in the weather with a change in the station, so the project never measures a trend across that date.
  - **Dates that don't exist.** Some river files from 1993 to 1997 include dates like February 30. Those rows are thrown out. To make sure the real dates weren't shifted too, the river's rises were checked against heavy rain at nearby weather stations: they happen on the same day or the next.
  - **Columns in a different order.** The weather files don't all list their measurements in the same order, so the code finds each column by its name, never by its position.
  - **Pumped storage mixed in.** The clue: Hyogo, a prefecture with large pumped-storage plants and little river hydro, still shows a steady amount of "hydro" every month.

### Step 3: Turn each day's numbers into a few numbers per year

- 46 years of daily numbers are far too many to compare by eye, so they're summed up.
- A **winter** here means December to March. Each winter at each weather station becomes four numbers:
  - **total snowfall:** all the new snow that fell, in cm;
  - **deepest snow:** the most snow on the ground at any one time;
  - **total precipitation:** all the rain and snow, measured as water;
  - **average temperature**.
- Each year at each river gauge becomes two numbers:
  - **spring flow:** the river's average flow from March to May, when most of the snow melts;
  - **the melt's midpoint:** the date by which half of all the river water from January to June has flowed past. If this date gets earlier over the years, the melt is coming earlier.
- Each spring at each weather station also gets one number: the **last day with snow on the ground**.
- Two fairness rules:
  - Only numbers that JMA itself marks as reliable are used.
  - A winter with more than 3 days of missing numbers is left out, so that a gap can't make a winter look less snowy than it really was.

### Step 4: Look for trends

A **trend** is a steady rise or fall over many years. For each one, the project asks two questions.

- **How big is it?** The project uses **Sen's slope**. Imagine drawing a straight line between every pair of years and measuring how steep each line is. Sen's slope is the middle steepness. Because it's the middle one, a single freak winter can't drag it much. It's given **per decade**, meaning per 10 years.
- **Is it real, or could it be luck?** The project uses the **Mann-Kendall test**. For every pair of years, it asks: is the later year higher or lower? If nothing were changing, "higher" and "lower" would come up about equally, like heads and tails. If "lower" comes up far more often, the fall is probably real.
- The answer comes as a **p-value**: how often luck alone would produce a trend this strong if nothing were really changing. A p-value under 0.05 (5%) counts as a **clear** trend. Above that, the trend might still be real, but we can't be sure.
- To compare the stations fairly, every station is measured over the same winters, 1989 to 2025, because one station's records only start in 1989.
- No trend is measured across a station change, as explained in step 2.

### Step 5: Compare snow with rivers, and rivers with electricity

- **Correlation** measures how closely two things rise and fall together. It's written as **r** and goes from −1 to 1:
  - r = 1: they move in perfect step. When one is high, so is the other.
  - r = 0: no link at all.
  - r = −1: perfect opposites.
  - Roughly, anything above 0.7 is a strong link.
- Each river is compared with the weather stations in the land that drains into it, averaged together.
- Before averaging, each station's winter is turned into a percentage of its usual winter. For example, 120% means 20% more snow than usual at that station. That way, a very snowy station and a less snowy one count equally.
- To check that a correlation isn't luck, the project shuffles the years 10,000 times, pairing each winter with a random spring, and counts how often the shuffled pairs match as well as the real ones. That count gives the p-value. If it almost never happens, the link is real.

### Step 6: Try other choices

- Every analysis involves choices. Is spring March to May, or April to June? Is a winter with 3 missing days OK, or should the limit be 0, or 10?
- The results were worked out again with other choices. Mostly the answers didn't change, so they don't depend on one lucky choice.
- Every choice is listed in [choices.md](choices.md), with whether changing it changed the answer.

### Step 7: Make the charts and write it up

- The analysis and the charts are in **notebooks** (documents that mix explanations, code and charts; see section 11): notebook 01 is a first look at three stations, 02 is the snow, and 03 is the rivers and hydropower.
- The project's front page, [README.md](../README.md), sums up the results.
- The picture at the top of the front page, the **snow stripes**, is drawn by a small separate program, `draw_stripes.py`, from the same database. It also saves the numbers behind the picture as a table, `figures/snow_stripes.csv`, which Excel can open.
- The **animation** below it is drawn the same way, by `draw_snow_to_power.py`. Its numbers are in `figures/snow_to_power_daily.csv` (the snow and the river, each day) and `figures/snow_to_power_monthly.csv` (the hydropower, each month).

### Step 8: Test the code

- **Tests** are small made-up examples where the right answer is known in advance. For example: make up a spring where snow lies on the ground until March 20 and is gone the next day, and check that the code says the last snowy day is day 79 of the year (31 days of January, plus 28 of February, plus 20 of March).
- There are 42 tests. If anyone changes the code and breaks something, a test fails and shows where.
- After every upload to GitHub, a robot runs all 42 tests and the whole build again on a fresh computer, and redraws the snow stripes and the animation (see "GitHub Actions" in section 11).

## 8. The results

### Stage 1: the snow is shrinking (winters 1989 to 2025)

- **Snowfall fell at 9 of the 10 stations** where it can be measured fairly, by about 9% every 10 years (the middle value). At 6 of them, the fall is clear.
  - At the other 4 of the 14 stations, the station or the way it measured snowfall changed, so no snowfall trend is measured there.
  - The one rise, at Nagaoka, the lowest station, is small and could easily be luck.
- **Temperatures rose** by about 0.2 °C every 10 years.
- **Total precipitation**, rain and snow together, **barely changed**. So about the same amount of water is falling but there's less snow, which fits more of it falling as rain.
- **A surprise:** the low, warmer stations aren't losing snow faster than the high ones.
- The answers stay the same with other choices.

### Stage 2: in Niigata, a snowy winter means a bigger spring river

- **The winter's deepest snow matches the next spring's river flow very closely:**
  - Horinouchi, on the Uono River: r = 0.90, over 34 springs;
  - Muikamachi, further up the Uono: r = 0.79;
  - Ojiya, on the main river: r = 0.68.
- The deepest snow predicts the river better than total snowfall, precipitation or temperature do.
- **In Nagano, at Tategahana, there's almost no link** (r = 0.10). Two likely reasons: the weather stations there sit in valleys far below the snowy mountains that feed the river, and big dams upstream hold back the meltwater and release it later.
- **The melt may be coming a little earlier.** At the three Niigata gauges, the melt's midpoint, around mid-April in a typical year, is moving 1 to 2 days earlier every 10 years. But it jumps around by weeks from one year to the next, so we can't be sure. Only Ojiya's change is clear on its own.
- **The weather stations agree.** The last day with snow on the ground is getting earlier at 11 of 13 stations, by about 2 days every 10 years (the middle value). Only Nagano's change is clear on its own.
- **Spring river flow itself hasn't steadily risen or fallen.** In the Uono valley, total snowfall has dropped since 1989, but the deepest snow hasn't, and the river follows the deepest snow.

### Stage 3: spring hydropower follows the snow and the river (springs 2017 to 2026)

- **Niigata makes more hydropower in spring after a snowier winter:** r = 0.72, over 10 springs. If there were no real link, luck would produce a match this strong only about 2% of the time (p = 0.02).
- **Nagano's hydropower follows its river** (r = 0.80 with Tategahana's spring flow, over 8 springs) **but not its valley snow** (r = −0.13).
- **Month by month, hydropower rises and falls with the river**, even when each month is compared only with the same month in other years, so it isn't just "spring always has more water than winter": r = 0.61 in Niigata and 0.52 in Nagano.
- Only 10 springs of data so far, and pumped storage is mixed in, so this stage is a first look.

### The whole story in two sentences

In Niigata, the snow at the end of winter is a good early sign of how much river water and hydropower the spring will bring. Snowfall is shrinking, but in the Uono valley the deepest snow, the part that matters most for spring water, hasn't shrunk yet, so neither has the spring river.

## 9. How to read the charts

The snow stripes and the animation come first and have their own colours. All the other charts share one simple style: blue for the data, grey for helper lines, and a **filled** dot for a clear result (p < 0.05) against a **hollow** (empty) dot for a result that isn't clear.

### The snow stripes

![Snow stripes: one stripe for each winter from 1989 to 2025](../figures/snow_stripes.png)

- Each stripe is one winter, from 1989 on the left to 2025 on the right. A winter is named by the year it starts, so 2019 means December 2019 to March 2020.
- The colour shows how much snow fell that winter compared with a typical winter at the same station. Grey is about typical (87% to 115% of it). Red is less snow, blue is more, and the darker the colour, the bigger the difference.
- The big band at the top is all 10 stations together (their average). Each thin row below it is one station, with its height above sea level. The highest is at the top.
- A striped cell is a winter with too many missing days to count.
- **What to notice:** before 2015, most winters are grey or blue. Since 2015, 8 of the 11 are red and none is blue. The least snowy, 2019–20, brought less than half the snow of a typical winter.

### The snow-to-power animation

![Animation of a typical year in Niigata, from October to September](../figures/snow_to_power.svg)

- It shows one typical year in Niigata, from October on the left to September on the right. A line sweeps across it three times, then the picture stays still. On a computer set to reduce motion, it's still from the start.
- **Typical** means the middle value (the median): for each day of the year, the middle of all the years measured. The snow and river lines are also **smoothed**: each day is averaged with the 3 days either side, so the lines show the season rather than every snowstorm or rainy day.
- **Top, snow on the ground:** the average of Niigata's 6 weather stations. It starts in early December, is deepest on 21 February at 166 cm, about the height of an adult, and has gone by late April.
- **Middle, river flow:** the Uono River at Horinouchi, the river whose spring flow follows the snow most closely. It's lowest in October, at about 70 m³/s. In winter it stays well below its spring peak, because much of the water is held in the snow. As the snow melts it climbs, to 352 m³/s on 22 April, nearly 5 times as much as in October.
- **Bottom, hydropower:** all the electricity Niigata's hydro plants make in each month. Each bar grows through its month. April (826 GWh) and May (790 GWh) are the biggest months, February the smallest (423 GWh).
- **Why does the river peak when the snow is gone?** The weather stations are in the valleys, where the snow melts first. The river is also fed by snow high in the mountains, which melts later.
- **What to notice:** the order. First the snow, then the river, then the power: winter's snow becomes spring's hydropower.

### The trend at each weather station

![Change per decade at each station](../figures/trends_by_station.png)

- Four panels, side by side: snowfall, deepest snow, precipitation and temperature.
- Each row is one weather station, with its height above sea level. The highest is at the top, the lowest at the bottom.
- The dot is the trend. Left of 0 means falling, right of 0 means rising. It's in % per decade, or °C per decade for temperature.
- The line through each dot shows the range the real trend probably lies in. If that line crosses 0, the real trend might be zero.
- "Station change" means no trend was measured there. The `*` marks Hakuba, just outside the basin.
- **What to notice:** in the snowfall panel, nearly every dot is left of 0. In the temperature panel, nearly every dot is right of 0.

### Deepest snow against spring river flow

![Deepest snow and the spring flow after it, at four gauges](../figures/snow_and_spring_flow.png)

- One panel for each river gauge.
- Each dot is one winter and the spring after it.
- Left to right: how deep the snow got, as a % of a usual winter (100 is usual).
- Bottom to top: how much water the river carried that spring, as a % of a usual spring.
- The grey line is the straight line that best fits the dots.
- **What to notice:** at Horinouchi, the dots hug the line, which is a strong link. At Tategahana, they're a scattered cloud: no link.

### The melt's midpoint each year

![The melt's midpoint each year at four gauges](../figures/melt_timing.png)

- One panel for each river gauge.
- The blue line is the date, each year, by which half of the January to June water had passed. Higher means later in spring, lower means earlier.
- The grey line is the trend. Sloping down means the melt is getting earlier.
- Gaps are years with too many missing days.
- **What to notice:** the blue line jumps around by weeks from year to year, while the grey line moves only a day or two per decade. That's why it's hard to be sure.

### The last day with snow on the ground

![Change in the last day with snow on the ground at each station](../figures/snow_cover_end.png)

- Read it like the first chart: one row per station. A dot left of 0 means the snow is disappearing earlier in spring.
- **What to notice:** most dots are left of 0, but most are hollow, so no single station is clear on its own, except Nagano (and Hakuba, outside the basin).

### Spring hydropower

![Spring hydro generation against snow and river flow](../figures/spring_hydro.png)

- Top row Niigata, bottom row Nagano.
- Left: hydropower against the deepest snow of the winter before. Right: hydropower against that spring's river flow.
- Each dot is one spring, labelled with its year. Higher means more electricity, in GWh.
- **What to notice:** top left (Niigata and its snow) and bottom right (Nagano and its river) slope up clearly. Bottom left (Nagano and its snow) is flat. Top right (Niigata and its river) has only 6 springs, too few to be sure.

## 10. What the project can't tell you

- **Only 10 springs of electricity data.** That's short: one unusual year can shift the result.
- **The weather stations are low.** They sit in towns and valleys, below the high mountains where much of the snow lies. And none of them measures how much water the snow holds.
- **The rivers aren't completely natural.** Dams store water, and power companies take water out of the river at some points and put it back further down.
- **A link isn't proof of a cause.** Correlation shows two things move together, not that one causes the other. Here the cause is very likely meltwater, but the numbers on their own don't prove it.
- **Pumped storage is mixed into the hydro figures**, and this data can't separate it out.

## 11. The tools, and the plugins

### Everyday computer things

- **File and folder:** a file is one document, such as a spreadsheet, a picture or some code. A folder holds files, like a drawer.
- **CSV file:** a table saved as plain text, with commas between the values. Excel can open it. The weather files are CSVs.
- **Excel file (.xlsx):** a spreadsheet file. The electricity figures come as Excel files.
- **ZIP file:** several files squeezed into one package. The river figures come as ZIP files.
- **Terminal:** a window where you type instructions instead of clicking. On Windows it's called **PowerShell**. Each typed instruction is a **command**, such as `python build.py`.

### Python and its add-ons

- **Python:** a programming language, a way of writing step-by-step instructions for the computer in something close to English. All the project's code is written in Python, version 3.14.
- **Packages:** add-ons that give Python extra abilities, a bit like apps on a phone. The project uses six:
  - **pandas:** handles tables, like Excel inside Python. It reads the files, sorts the days into winters and adds them up.
  - **NumPy:** fast maths on long lists of numbers, used for the trends and correlations.
  - **DuckDB:** a **database**, an organised collection of tables, kept in a single file (`data/processed/snow_hydro.duckdb`). You ask a database questions in a language called **SQL**, for example "give me every winter's snowfall at Koide".
  - **matplotlib:** draws the charts.
  - **JupyterLab:** opens and runs notebooks (below) in a web browser. It comes with a helper called **nbconvert**, which runs a whole notebook from top to bottom in one go, to refresh its results.
  - **openpyxl:** lets pandas open Excel files.
- **pip:** Python's installer, a bit like an app store. It downloads and installs packages.
- **requirements.txt:** the shopping list for pip: the six packages and their exact versions. Exact versions mean everyone gets the same results.
- **Virtual environment (the `.venv` folder):** a private toolbox for this one project. Its packages are kept separate from the rest of the computer, so other projects can't interfere.
- **unittest:** Python's built-in tool for running tests (step 8 in section 7).
- **Notebooks (`.ipynb` files):** documents that mix explanations, code and the code's results, such as tables and charts. You can read them like a report, or run the code yourself.

### VS Code and its plugins

- **VS Code (Visual Studio Code):** a free program from Microsoft for opening and editing code, a bit like Word but for code.
- **Extensions:** plugins that add features to VS Code. The project suggests two, listed in `.vscode/extensions.json`, so VS Code offers to install them when the project is opened:
  - **Python** (by Microsoft): understands Python code. It colours the code to make it easier to read, points out mistakes, and runs it.
  - **Jupyter** (by Microsoft): opens and runs notebooks inside VS Code.

### Saving and sharing: Git and GitHub

- **Git:** keeps a history of every version of the project. Each saved step is a **commit**, like a save point in a video game, with a short note saying what changed. You can go back to any save point, so nothing is ever lost.
- **Repository (repo):** the project folder together with its whole history.
- **GitHub:** a website that keeps a copy of a Git repository online. Uploading commits to it is called **pushing**. This project is **private** on GitHub, so only its owner, and anyone they invite, can see it.
- **GitHub Actions:** a robot on GitHub. After every upload, it borrows a fresh computer, installs Python and the packages, runs the 42 tests, runs the whole build and redraws the snow stripes and the animation. Then it shows a ✓ if everything passed or an ✗ if something failed, and GitHub sends an email when something fails. Its instructions are in `.github/workflows/tests.yml`. The robot uses two ready-made plugins, called **actions**, made by GitHub:
  - **checkout:** copies the project onto the robot's computer;
  - **setup-python:** installs Python there.

### The AI assistant and its plugins

The project was built with the help of **Claude Code**, an AI assistant made by the company Anthropic. It works in the terminal: it can read and write files, run commands and look things up, and the author decides what it's allowed to do. For example, it needed permission to upload to GitHub. The author chose the topic, downloaded the files that had to be downloaded by hand, and approved the steps. Claude Code wrote most of the code and the documents, and ran the checks.

What it used:

- **Its built-in tools:** reading files, writing and editing files, searching through files, running commands in PowerShell, reading web pages (such as the data websites' instructions), and asking the author questions. It can also send helper copies of itself to look into side questions.
- **The GitHub connector:** a plugin that lets it work with GitHub directly. (Technically it's an "MCP server", a standard way to plug an outside service into an AI assistant.) It used it to create the private repository, and to look things up on GitHub, such as the newest versions of the GitHub Actions plugins.
- **A chart design guide:** a plugin of design rules (a "skill" called dataviz) that it follows when making charts: one blue for the data and grey for everything else, filled and hollow dots for clear and unclear results, thin lines, labels that don't overlap, and looking at every finished chart as a picture to catch mistakes. For the snow stripes' red, grey and blue, and the animation's two blues and amber, it also ran the guide's colour checker, a small program that measures whether colour-blind readers can tell the colours apart.

### Other things used

- **A web browser:** for downloading the files by hand, and for looking at the project on GitHub.
- **Get-FileHash:** a PowerShell command that works out a file's fingerprint (its checksum).

## 12. Where to find each part

| Folder or file | What's in it |
|---|---|
| `README.md` | The front page: the question and the results |
| `data/raw/` | The downloaded files, never edited |
| `data/manifest.csv` | Where each file came from, and its fingerprint |
| `config/` | Lists of the weather stations and river gauges used |
| `pipeline/` | The code that reads, checks and calculates. A pipeline is a chain of steps, like an assembly line. |
| `build.py` | The one command that runs the whole pipeline |
| `draw_stripes.py` | Draws the snow stripes at the top of the README |
| `draw_snow_to_power.py` | Draws the animation of a typical year below them |
| `tests/` | The 42 tests |
| `notebooks/` | The analysis, step by step |
| `figures/` | The charts, and the numbers behind the snow stripes and the animation |
| `docs/` | Notes on where the data comes from, what each table means, the choices made, and this guide |
| `.github/workflows/` | The instructions for the GitHub Actions robot |

## 13. How to explain the project to someone else

**In 30 seconds:**

> This project looks at whether winter snow in Japan's Shinano River basin predicts how much water the rivers carry in spring, and how much hydropower the region makes. It uses 46 years of daily weather data from 15 stations, river flow going back to 1960 from 4 measuring points, and 10 years of monthly electricity data, all from the Japanese government. Snowfall has dropped about 9% per decade since 1989. In Niigata, the winter's deepest snow predicts the next spring's river flow very closely, and spring hydropower is higher after snowy winters. It's built as a tested pipeline: the raw files are kept untouched with fingerprints, every file is checked automatically, and GitHub re-runs the tests after every change.

**Questions people often ask:**

- **How do you know the results are right?** Four ways. The raw files are fingerprinted, so they can't have changed. Every file is checked before it's used. 42 tests check the maths against examples with known answers. And every result was worked out again with other choices.
- **What was the hardest part?** Messy real-world data: a station change nobody had flagged, dates that don't exist, files with columns in different orders, and electricity figures with pumped storage mixed in.
- **Why the deepest snow, not total snowfall?** It predicted best. It also makes sense: total snowfall counts snow that melted or packed down soon after it fell, while the deepest snow is closer to how much water is sitting on the ground, waiting to melt.
- **Why doesn't it work in Nagano?** Probably because the weather stations there are in valleys far below the snowy mountains, and big dams store the meltwater and release it later.
- **What would come next?** Adding each new spring of electricity data as it's published, using MLIT's snow measurements higher up in the mountains, and looking at older electricity data (2004 to 2015), which lists pumped storage separately.

## 14. Words to know

- **Basin (river basin):** all the land whose rain and snow drain into one river.
- **Catchment:** the land that drains to one point on a river, such as a gauge.
- **Checksum:** a file's fingerprint, a code worked out from its contents that changes if the file changes.
- **Commit:** a saved step in the project's history.
- **Correlation (r):** how closely two things rise and fall together, from −1 to 1.
- **Dam, reservoir:** a wall across a river, and the lake it holds back.
- **Decade:** 10 years.
- **Elevation:** height above sea level.
- **Fiscal year:** in Japan, April to March.
- **Gauge:** a measuring point on a river.
- **GWh, MWh, kWh:** amounts of electricity. 1 GWh = 1,000 MWh = 1,000,000 kWh.
- **Hydropower:** electricity made from moving water.
- **m³/s:** cubic metres of water per second, the measure of river flow.
- **Median:** the middle value when numbers are sorted. Unlike an average, one extreme value can't drag it.
- **Melt's midpoint:** the date by which half of the January to June river water has passed.
- **p-value:** how often luck alone would give a result this strong if nothing real were happening. Under 0.05 counts as clear.
- **Precipitation:** all the water that falls from the sky: rain, plus snow counted as melted water.
- **Prefecture:** one of Japan's 47 regions, like a state or province.
- **Pumped storage:** a hydro plant that pumps water uphill to use later, like a battery.
- **Push:** to upload commits to GitHub.
- **Sen's slope:** the middle steepness of the lines between every pair of years, a trend that one odd year can't drag much.
- **Smoothing:** averaging each day with the days around it, so a line shows the season instead of day-to-day jumps.
- **SVG:** a picture format made of shapes and text instead of pixels, so it stays sharp at any size. The animation is an SVG that moves by itself.
- **Trend:** a steady rise or fall over many years.
- **Tributary:** a smaller river that joins a bigger one.
- **Turbine:** a wheel with blades that moving water (or wind, or steam) spins.
- **Upstream, downstream:** toward a river's source, and toward the sea.
