import csv
import json
import os
import tempfile
import zipfile

import requests


def download():
    source = "http://api.worldbank.org/countries/all/indicators/SP.POP.TOTL?downloadformat=csv"

    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmpfile:
        response = requests.get(source)
        response.raise_for_status()
        tmpfile.write(response.content)
        archive_path = tmpfile.name

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            with zipfile.ZipFile(archive_path, "r") as zip_ref:
                zip_ref.extractall(tmpdir)

            for root, _, files in os.walk(tmpdir):
                for name in files:
                    if name.startswith("API_SP.POP.TOTL_DS2_") and name.endswith(
                        ".csv"
                    ):
                        output_path = os.path.join("data", "population.csv")
                        process(os.path.join(root, name), output_path)
                        return
    finally:
        os.unlink(archive_path)

    raise FileNotFoundError("Could not find population CSV in downloaded archive")


def process(filename, output_path):
    with open(filename) as fo:
        lines = [row for row in csv.reader(fo)]
    headings = lines[4]
    lines = lines[5:]

    outheadings = ["Country Name", "Country Code", "Year", "Value"]
    outlines = []

    for row in lines:
        for idx, year in enumerate(headings[4:]):
            if row[idx + 4]:
                value = row[idx + 4]
                outlines.append(row[:2] + [int(year), value])

    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(outheadings)
        writer.writerows(outlines)


# World Bank codes for regional and income-group aggregates, not individual countries.
AGGREGATE_CODES = {
    "AFE", "AFW", "ARB", "CEB", "CSS", "EAP", "EAR", "EAS", "ECA", "ECS",
    "EMU", "EUU", "FCS", "HIC", "HPC", "IBD", "IBT", "IDA", "IDB", "IDX",
    "INX", "LAC", "LCN", "LDC", "LIC", "LMC", "LMY", "LTE", "MEA", "MIC",
    "MNA", "NAC", "OED", "OSS", "PRE", "PSS", "PST", "SAS", "SSA", "SSF",
    "SST", "TEA", "TEC", "TLA", "TMN", "TSA", "TSS", "UMC", "WLD", "FCV",
}


def year_reached(world, target):
    """Calendar year in which the world passed `target`, from the midyear figures.

    Taking the first midyear figure above the target dates a crossing in the second half of a year
    to the year after: 7.99 billion at mid-2022 and 8.06 billion at mid-2023 means 8 billion fell in 2022.
    """
    after = min(y for y in world if world[y] >= target)
    if after - 1 not in world:
        return after
    before = world[after - 1]
    return int(after - 0.5 + (target - before) / (world[after] - before))


def billions(value):
    return f"{value / 1e9:.2f} billion"


def summarise(path):
    """The facts the README opening, "What stands out" and the chart quote.

    Every number is computed from population.csv so the text never goes stale.
    """
    values, names = {}, {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            values.setdefault(row["Country Code"], {})[int(row["Year"])] = float(row["Value"])
            names[row["Country Code"]] = row["Country Name"]
    world = values["WLD"]
    first_year, latest = min(world), max(world)
    countries = sorted(
        (c for c in values if c not in AGGREGATE_CODES and latest in values[c]),
        key=lambda c: values[c][latest],
        reverse=True,
    )
    growth = {y: world[y] / world[y - 1] - 1 for y in world if y - 1 in world}
    peak_growth_year = max(growth, key=growth.get)
    return {
        "first_year": first_year,
        "latest": latest,
        "world": world[latest],
        "world_first": world[first_year],
        "multiple": world[latest] / world[first_year],
        "billion_years": [
            (n, year_reached(world, n * 1e9))
            for n in range(4, int(world[latest] // 1e9) + 1)
        ],
        "peak_growth": growth[peak_growth_year],
        "peak_growth_year": peak_growth_year,
        "latest_growth": growth[latest],
        "largest": [(names[c], values[c][latest]) for c in countries[:2]],
    }


def opening_sentence(s):
    (first, first_value), (second, second_value) = s["largest"]
    return (
        f"The world's population was {billions(s['world'])} in {s['latest']}, according to the World Bank; "
        f"the most populous countries were {first} ({billions(first_value)}) and {second} ({billions(second_value)})."
    )


def stands_out(s):
    milestones = " and ".join(f"{n} billion in {y}" for n, y in s["billion_years"][-2:])
    return (
        f"The world's population has grown to {s['multiple']:.1f} times its {s['first_year']} level of "
        f"{billions(s['world_first'])}, passing {milestones}. Growth peaked at "
        f"{s['peak_growth']:.1%} a year in {s['peak_growth_year']} and had slowed to "
        f"{s['latest_growth']:.1%} by {s['latest']}."
    )


def update_readme(s, path="README.md"):
    """Rewrite the README's opening paragraph and its "What stands out" section from the data."""
    with open(path) as f:
        text = f.read()
    head, rest = text.split("\n## What stands out\n", 1)
    _, after = rest.split("\n## ", 1)
    intro = head.split("\n\n", 1)[1]
    text = f"{opening_sentence(s)}\n\n{intro}\n## What stands out\n\n{stands_out(s)}\n\n## {after}"
    with open(path, "w") as f:
        f.write(text)


NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def times_in_words(multiple):
    """2.7 -> "nearly three times"; 2.3 -> "more than two times"."""
    whole = int(multiple)
    if multiple - whole >= 0.5:
        return f"nearly {NUMBER_WORDS.get(whole + 1, whole + 1)} times"
    return f"more than {NUMBER_WORDS.get(whole, whole)} times"


def latest_milestone(s):
    return s["billion_years"][-1]


def page_description(s):
    n, year = latest_milestone(s)
    return (
        f"The world's population passed {n} billion in {year}, {times_in_words(s['multiple'])} the "
        f"{round(s['world_first'] / 1e9)} billion of {s['first_year']}. Population of every country, region and "
        f"income group each year since {s['first_year']}, from the World Bank."
    )


def view_title(s):
    n, year = latest_milestone(s)
    return f"The world's population passed {n} billion in {year}"


def view_description(s):
    decade = s["peak_growth_year"] // 10 * 10
    latest = "under 1% now" if s["latest_growth"] < 0.01 else f"{s['latest_growth']:.1%} by {s['latest']}"
    return (
        f"World population each year since {s['first_year']}, in billions. It has grown {s['multiple']:.1f} times "
        f"since {s['first_year']}, and growth has slowed from {s['peak_growth']:.1%} a year in the {decade}s to {latest}."
    )


def update_datapackage(s, path="datapackage.json"):
    with open(path) as f:
        dp = json.load(f)
    dp["title"] = "Population by Country and Region"
    dp["description"] = page_description(s)
    dp["temporalCoverage"] = f"{s['first_year']}/{s['latest']}"
    for view in dp.get("views", []):
        if view.get("name") == "world-population":
            view["title"] = view_title(s)
            view["description"] = view_description(s)
    with open(path, "w") as f:
        json.dump(dp, f, indent=2, ensure_ascii=False)
        f.write("\n")


def summarise_and_update():
    s = summarise(os.path.join("data", "population.csv"))
    update_datapackage(s)
    update_readme(s)


if __name__ == "__main__":
    download()
    summarise_and_update()
