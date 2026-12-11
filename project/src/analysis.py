from pathlib import Path
from load_data import load_rows
import numpy as np
import matplotlib.pyplot as plt

def to_float(text):
    if not text or text == "NA":
        return None
    try:
        return float(text)
    except ValueError:
        return None

def total_box_office(rows):
    s = 0.0
    for row in rows:
        val = to_float(row["worldwide_box_office"])
        if val is not None:
            s += val
    return s

def totals_by_column(rows, col):
    res = {}
    for row in rows:
        key = row[col].strip()
        val = to_float(row["worldwide_box_office"])
        if key and key != "NA" and val is not None:
            if key not in res:
                res[key] = 0.0
            res[key] += val
    return res

def box_office_by_year(rows):
    res = {}
    for row in rows:
        date = row["release_date"].strip()
        val = to_float(row["worldwide_box_office"])
        if len(date) >= 4 and date[:4].isdigit() and val is not None:
            year = int(date[:4])
            if year not in res:
                res[year] = 0.0
            res[year] += val
    return res

def avg_box_office(rows, col, target):
    s = 0.0
    cnt = 0
    for row in rows:
        if row[col].strip() == target:
            val = to_float(row["worldwide_box_office"])
            if val is not None:
                s += val
                cnt += 1
    if cnt == 0:
        return 0.0
    return s / cnt

def avg_roi(rows):
    res = []
    for row in rows:
        box = to_float(row["worldwide_box_office"])
        budget = to_float(row["budget_low"])
        if box is not None and budget is not None and budget > 0:
            res.append(box / budget)
    if not res:
        return 0.0
    return sum(res) / len(res)

def numpy_stats(rows):
    box_list = []
    pairs = []

    for row in rows:
        box = to_float(row["worldwide_box_office"])
        budget = to_float(row["budget_low"])
        if box is not None:
            box_mln = box / 1_000_000
            box_list.append(box_mln)
            if budget is not None:
                pairs.append([budget / 1_000_000, box_mln])

    values = np.array(box_list)
    print("Форма массива сборов:", values.shape)
    print("Среднее и максимум (млн $):", round(values.mean(), 2), round(values.max(), 2))

    above_average = values[values > values.mean()]
    print("Фильмов со сборами выше среднего:", len(above_average))

    table = np.array(pairs)
    print("Форма таблицы [бюджет, сборы]:", table.shape)
    print("Первые 3 строки и 2 столбца:\n", np.round(table[:3, :2], 2))

def make_charts(rows, charts_dir):
    charts_dir.mkdir(exist_ok=True)

    # 1. Линия: сборы по годам
    yearly = box_office_by_year(rows)
    years = sorted(yearly.keys())
    year_vals = []
    for y in years:
        year_vals.append(yearly[y] / 1_000_000)

    max_val = max(year_vals)
    max_year = years[year_vals.index(max_val)]

    fig, ax = plt.subplots()
    ax.plot(years, year_vals, marker="o")
    ax.annotate(f"{max_year} ({max_val:.0f} млн)", xy=(max_year, max_val),
                xytext=(max_year + 2, max_val - 200))
    ax.set_title("Мировые сборы экранизаций видеоигр по годам")
    ax.set_xlabel("Год выхода")
    ax.set_ylabel("Сборы, млн $")
    ax.grid(True)
    fig.savefig(charts_dir / "01_by_year.png", dpi=160, bbox_inches="tight")
    plt.close()

    # 2. Столбцы: топ-5 издателей
    by_pub = totals_by_column(rows, "original_game_publisher")
    pairs = []
    for name, val in by_pub.items():
        pairs.append((val, name))
    pairs.sort(reverse=True)
    top5 = pairs[:5]

    names = []
    pub_vals = []
    for val, name in top5:
        if " | " in name:
            short_name = "Nintendo +\nPokémon"
        else:
            short_name = name
        names.append(short_name)
        pub_vals.append(round(val / 1_000_000))

    fig, ax = plt.subplots()
    bars = ax.bar(names, pub_vals)
    ax.bar_label(bars)
    ax.set_ylim(0, max(pub_vals) * 1.15)
    ax.set_title("Топ-5 издателей игр по мировым сборам экранизаций")
    ax.set_xlabel("Издатель оригинальной игры")
    ax.set_ylabel("Сборы, млн $")
    fig.savefig(charts_dir / "02_by_publisher.png", dpi=160, bbox_inches="tight")
    plt.close()

    # 3. Гистограмма: оценки критиков
    ratings = []
    for r in rows:
        score = to_float(r["rotten_tomatoes"])
        if score is not None:
            ratings.append(score)

    fig, ax = plt.subplots()
    ax.hist(ratings, bins=10, edgecolor="black")
    ax.set_title("Распределение оценок критиков (Rotten Tomatoes)")
    ax.set_xlabel("Рейтинг, %")
    ax.set_ylabel("Количество экранизаций")
    ax.grid(axis="y")
    fig.savefig(charts_dir / "03_ratings_hist.png", dpi=160, bbox_inches="tight")
    plt.close()

    # 4. Scatter: бюджет и мировые сборы
    budgets = []
    boxes = []
    for r in rows:
        b = to_float(r["budget_low"])
        box = to_float(r["worldwide_box_office"])
        if b is not None and box is not None:
            budgets.append(b / 1_000_000)
            boxes.append(box / 1_000_000)

    fig, ax = plt.subplots()
    ax.scatter(budgets, boxes, s=70, alpha=0.7)
    ax.set_title("Зависимость мировых сборов от бюджета")
    ax.set_xlabel("Бюджет, млн $")
    ax.set_ylabel("Мировые сборы, млн $")
    ax.grid(True)
    fig.savefig(charts_dir / "04_budget_vs_box_office.png", dpi=160, bbox_inches="tight")
    plt.close()

def main():
    base = Path(__file__).parent.parent
    rows = load_rows(base / "data" / "source.csv")

    total = total_box_office(rows)

    by_cat = totals_by_column(rows, "category")
    top_cat = max(by_cat, key=by_cat.get)

    by_pub = totals_by_column(rows, "original_game_publisher")
    top_pub = max(by_pub, key=by_pub.get)

    yearly = box_office_by_year(rows)
    box_2023 = yearly.get(2023, 0.0)

    nintendo = avg_box_office(rows, "original_game_publisher", "Nintendo")
    capcom = avg_box_office(rows, "original_game_publisher", "Capcom")
    roi = avg_roi(rows)

    lines = [
        f"Строк в файле: {len(rows)}",
        f"Общие мировые сборы: {total:,.0f} $".replace(",", " "),
        f"Лидирующая категория: {top_cat} ({by_cat[top_cat]:,.0f} $)".replace(",", " "),
        f"Лидирующий издатель: {top_pub} ({by_pub[top_pub]:,.0f} $)".replace(",", " "),
        f"Мировые сборы в 2023 году: {box_2023:,.0f} $".replace(",", " "),
        f"Средние сборы фильмов по играм Nintendo: {nintendo:,.0f} $".replace(",", " "),
        f"Средние сборы фильмов по играм Capcom: {capcom:,.0f} $".replace(",", " "),
        f"Средняя окупаемость (сборы / бюджет): {roi:.2f}",
    ]

    text = "\n".join(lines) + "\n"
    print(text)

    out_file = base / "results" / "answers.txt"
    out_file.parent.mkdir(exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(text)
    numpy_stats(rows)
    make_charts(rows, base / "charts")

if __name__ == "__main__":
    main()