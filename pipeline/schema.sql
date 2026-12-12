-- Tables in data/processed/snow_hydro.duckdb. build.py creates them from the raw files in data/raw.
-- docs/data-dictionary.md explains each table in more detail.

CREATE TABLE stations (
    station_no      INTEGER PRIMARY KEY,  -- JMA station number (観測所番号)
    obsdl_code      VARCHAR NOT NULL,     -- the station's code on JMA's download page
    name_en         VARCHAR NOT NULL,
    name_ja         VARCHAR NOT NULL,
    prefecture      VARCHAR NOT NULL,     -- as JMA writes it: 長野 (Nagano) or 新潟 (Niigata)
    lat             DOUBLE NOT NULL,      -- degrees north
    lon             DOUBLE NOT NULL,      -- degrees east
    elevation_m     INTEGER NOT NULL,
    snow_list_since DATE NOT NULL,        -- when it joined JMA's list of snow stations
    in_basin        BOOLEAN NOT NULL,     -- false for neighbours just outside the Shinano basin
    raw_file        VARCHAR NOT NULL      -- the daily file, as a path under data/
);

CREATE TABLE station_changes (
    station_no INTEGER NOT NULL REFERENCES stations (station_no),
    first_day  DATE NOT NULL,     -- the first day measured after the change
    reason     VARCHAR NOT NULL,  -- the evidence, since JMA's homogeneity numbers don't flag it
    PRIMARY KEY (station_no, first_day)
);

CREATE TABLE jma_daily (
    station_no  INTEGER NOT NULL REFERENCES stations (station_no),
    date        DATE NOT NULL,
    element     VARCHAR NOT NULL,   -- temp_mean_c, temp_max_c, temp_min_c, precip_mm, snowfall_cm, snow_depth_cm
    value       DOUBLE,             -- empty when nothing was measured
    quality     TINYINT NOT NULL,   -- 品質情報: 8 normal, 5 quasi-normal, 4 too few observations, 2 questionable, 1 missing, 0 not observed
    homogeneity SMALLINT NOT NULL,  -- 均質番号: goes up when the station or the way it measures changes
    PRIMARY KEY (station_no, date, element)
);

CREATE TABLE season_metrics (
    station_no   INTEGER NOT NULL REFERENCES stations (station_no),
    season       SMALLINT NOT NULL,  -- the year the season starts: 1990 covers December 1990 to March 1991
    metric       VARCHAR NOT NULL,   -- snowfall_cm, precip_mm, temp_mean_c, snow_depth_max_cm, deep_snow_days,
                                     -- snow_cover_end_day (the last day from January to June with snow on the ground)
    value        DOUBLE,
    days_missing SMALLINT NOT NULL,  -- December to March days without a usable value (for snow_cover_end_day:
                                     -- January 1 to the first bare day after the snow)
    complete     BOOLEAN NOT NULL,   -- true when days_missing is 3 or fewer
    homogeneity  SMALLINT NOT NULL,  -- the element's homogeneity number that winter (the higher one if it changed)
    PRIMARY KEY (station_no, season, metric)
);

CREATE TABLE gauges (
    gauge_id VARCHAR PRIMARY KEY,  -- MLIT's 15-digit station ID, as in the gauge page's address
    name_ja  VARCHAR NOT NULL,
    name_en  VARCHAR NOT NULL,
    river_ja VARCHAR NOT NULL,
    river_en VARCHAR NOT NULL,
    raw_file VARCHAR NOT NULL      -- the bulk download, as a path under data/
);

CREATE TABLE gauge_stations (  -- the weather stations in each gauge's catchment
    gauge_id   VARCHAR NOT NULL REFERENCES gauges (gauge_id),
    station_no INTEGER NOT NULL REFERENCES stations (station_no),
    PRIMARY KEY (gauge_id, station_no)
);

CREATE TABLE river_daily (
    gauge_id VARCHAR NOT NULL REFERENCES gauges (gauge_id),
    date     DATE NOT NULL,
    flow_m3s DOUBLE,            -- the day's mean flow, m³/s; empty when missing
    status   TINYINT NOT NULL,  -- 属性: 0 valid, 1 missing, 2 estimated, 3 station closed, 8 water level affected by construction
    PRIMARY KEY (gauge_id, date)
);

CREATE TABLE river_metrics (
    gauge_id     VARCHAR NOT NULL REFERENCES gauges (gauge_id),
    year         SMALLINT NOT NULL,
    metric       VARCHAR NOT NULL,   -- spring_flow_m3s: mean flow, March to May; half_flow_day: the day
                                     -- of the year by which half of the January-June flow has passed
    value        DOUBLE,
    days_missing SMALLINT NOT NULL,  -- days in the metric's months without a value
    complete     BOOLEAN NOT NULL,   -- true when days_missing is 3 or fewer
    PRIMARY KEY (gauge_id, year, metric)
);

CREATE TABLE river_trends (
    gauge_id         VARCHAR NOT NULL REFERENCES gauges (gauge_id),
    metric           VARCHAR NOT NULL,
    first_year       SMALLINT NOT NULL,
    last_year        SMALLINT NOT NULL,
    n_years          SMALLINT NOT NULL,  -- complete years used
    median_value     DOUBLE NOT NULL,    -- the median year
    slope_per_decade DOUBLE NOT NULL,    -- Sen's slope, in the metric's unit per 10 years
    slope_low        DOUBLE NOT NULL,    -- 95% confidence interval of the slope
    slope_high       DOUBLE NOT NULL,
    mk_s             INTEGER NOT NULL,   -- Mann-Kendall S: pairs of years that rise minus pairs that fall
    p_value          DOUBLE NOT NULL,    -- two-sided Mann-Kendall p-value
    PRIMARY KEY (gauge_id, metric)
);

CREATE TABLE generation_monthly (
    month        DATE NOT NULL,     -- the first day of the month
    prefecture   VARCHAR NOT NULL,  -- as the energy agency writes it, e.g. 長野県 (Nagano) or 新潟県 (Niigata)
    source       VARCHAR NOT NULL,  -- hydro (including pumped storage), thermal, nuclear, wind, solar, geothermal,
                                    -- battery, new_energy_total, other, total, and the parts of thermal
                                    -- burning biomass or waste: biomass_in_thermal, waste_in_thermal
    mwh          DOUBLE NOT NULL,   -- electricity generated, MWh (the table's 1,000 kWh)
    published_on DATE,              -- the sheet's 公表時点: a later publication can revise the values
    raw_file     VARCHAR NOT NULL,  -- the workbook, as a path under data/
    PRIMARY KEY (month, prefecture, source)
);

CREATE TABLE trends (
    station_no       INTEGER NOT NULL REFERENCES stations (station_no),
    metric           VARCHAR NOT NULL,
    period           VARCHAR NOT NULL,  -- 'all': every complete winter; 'common': only the winters all stations cover
    first_season     SMALLINT NOT NULL,
    last_season      SMALLINT NOT NULL,
    n_seasons        SMALLINT NOT NULL, -- complete winters used
    median_value     DOUBLE NOT NULL,   -- the median winter in those years
    slope_per_decade DOUBLE NOT NULL,   -- Sen's slope, in the metric's unit per 10 years
    slope_low        DOUBLE NOT NULL,   -- 95% confidence interval of the slope
    slope_high       DOUBLE NOT NULL,
    mk_s             INTEGER NOT NULL,  -- Mann-Kendall S: pairs of winters that rise minus pairs that fall
    p_value          DOUBLE NOT NULL,   -- two-sided Mann-Kendall p-value
    PRIMARY KEY (station_no, metric, period)
);
