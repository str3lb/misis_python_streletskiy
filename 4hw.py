from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = (
    BASE_DIR / "tested.xls"
    if (BASE_DIR / "tested.xls").exists()
    else BASE_DIR / "tested.csv"
)

REQUIRED_COLS = ["Age", "Sex", "Pclass", "Fare", "Embarked", "Cabin", "Survived"]

df = pd.read_csv(DATA_FILE)
missing_cols = [col for col in REQUIRED_COLS if col not in df.columns]
if missing_cols:
  raise ValueError(f"Отсутствуют обязательные столбцы: {missing_cols}")

survived_vals = set(df["Survived"].dropna().unique())
if not survived_vals.issubset({0, 1}) or len(survived_vals) == 0:
  raise ValueError(f"Некорректные значения Survived: {survived_vals}")

size_before = df.shape
print("Файл проверен:", DATA_FILE.name)

n_input = input("Введите количество строк (по умолчанию 5): ").strip()
n = int(n_input) if n_input.isdigit() and int(n_input) > 0 else 5
print(df.head(n))

print(df.tail(5))

print("Количество строк:", df.shape[0])
print("Количество столбцов:", df.shape[1])

print(list(df.columns))

print(df.dtypes)

numbers = ["Age", "SibSp", "Parch", "Fare"]
categories = [
    "PassengerId",
    "Survived",
    "Pclass",
    "Name",
    "Sex",
    "Ticket",
    "Cabin",
    "Embarked",
]
print("Числовые:", numbers)
print("Категориальные:", categories)

for col in numbers:
  print(f"--- {col} ---")
  print("Среднее:", df[col].mean())
  print("Медиана:", df[col].median())
  print("Минимум:", df[col].min())
  print("Максимум:", df[col].max())
  print("Стандартное отклонение:", df[col].std())

print(df["Pclass"].value_counts().sort_index())

print("Уникальных портов Embarked:", df["Embarked"].nunique())

missing = df.isna().sum()
print(missing)

procent = (missing / df.shape[0]) * 100
print(procent)

print("Максимум пропусков:", missing.idxmax())

before = [
    df["Age"].mean(),
    df["Age"].median(),
    df["Age"].min(),
    df["Age"].max(),
    df["Age"].std(),
    df["Age"].count(),
]
print("До заполнения:", before)

median_age = before[1]
df["Age"] = df["Age"].fillna(median_age)

after = [
    df["Age"].mean(),
    df["Age"].median(),
    df["Age"].min(),
    df["Age"].max(),
    df["Age"].std(),
    df["Age"].count(),
]
print("После заполнения:", after)

comparison = pd.DataFrame({
    "Показатель": [
        "Среднее арифметическое",
        "Медиана",
        "Минимальный возраст",
        "Максимальный возраст",
        "Стандартное отклонение",
        "Количество известных значений",
    ],
    "До обработки": before,
    "После обработки": after,
})
print(comparison.to_string(index=False))

df = df.dropna(subset=["Embarked"]).copy()

cabin_na_pct = df["Cabin"].isna().mean() * 100
print("Процент пропусков в Cabin:", round(cabin_na_pct, 2))
if cabin_na_pct > 50:
  df = df.drop(columns=["Cabin"])
  print("Столбец Cabin удалён")
else:
  print("Столбец Cabin не удалён")

print(df.isna().sum())

print("Размер таблицы до обработки:", size_before)
print("Размер таблицы после обработки:", df.shape)

age = df["Age"].to_numpy(dtype=float)
sex = df["Sex"].to_numpy()
survived = df["Survived"].to_numpy()
fare = df["Fare"].to_numpy(dtype=float)

print("Общий процент выживших:", np.mean(survived) * 100)

print("Мужчины (% выживших):", np.mean(survived[sex == "male"]) * 100)
print("Женщины (% выживших):", np.mean(survived[sex == "female"]) * 100)

print("Средний возраст мужчин:", np.mean(age[sex == "male"]))
print("Средний возраст женщин:", np.mean(age[sex == "female"]))

male_surv = age[(sex == "male") & (survived == 1)]
male_dead = age[(sex == "male") & (survived == 0)]
female_surv = age[(sex == "female") & (survived == 1)]
female_dead = age[(sex == "female") & (survived == 0)]

print(
    "Выжившие мужчины (средний возраст):",
    np.mean(male_surv) if len(male_surv) > 0 else np.nan,
)
print(
    "Погибшие мужчины (средний возраст):",
    np.mean(male_dead) if len(male_dead) > 0 else np.nan,
)
print(
    "Выжившие женщины (средний возраст):",
    np.mean(female_surv) if len(female_surv) > 0 else np.nan,
)
print(
    "Погибшие женщины (средний возраст):",
    np.mean(female_dead) if len(female_dead) > 0 else np.nan,
)

print("Минимум Fare:", np.nanmin(fare))
print("Максимум Fare:", np.nanmax(fare))
print("Среднее Fare:", np.nanmean(fare))

print("Стандартное отклонение возраста (ddof=1):", np.std(age, ddof=1))

result = pd.DataFrame({
    "Пол": ["Мужчины", "Женщины"],
    "Процент выживших": [
        np.mean(survived[sex == "male"]) * 100,
        np.mean(survived[sex == "female"]) * 100,
    ],
    "Средний возраст": [
        np.mean(age[sex == "male"]),
        np.mean(age[sex == "female"]),
    ],
    "Возраст выживших": [
        np.mean(male_surv) if len(male_surv) > 0 else np.nan,
        np.mean(female_surv) if len(female_surv) > 0 else np.nan,
    ],
    "Возраст погибших": [
        np.mean(male_dead) if len(male_dead) > 0 else np.nan,
        np.mean(female_dead) if len(female_dead) > 0 else np.nan,
    ],
})
print(result.to_string(index=False))

res1 = df[(df["Sex"] == "male") & (df["Age"] > 30) & (df["Pclass"] == 1)]
print("Задание 1 — количество пассажиров:", res1.shape[0])
print(res1.head(10))

res2 = df[((df["Age"] < 18) | (df["Sex"] == "female")) & (df["Survived"] == 1)]
print("Задание 2 — количество пассажиров:", res2.shape[0])

third = df[df["Pclass"] == 3]
average = third["Fare"].mean()
res3 = third[third["Fare"] > average]
print("Задание 3 — количество пассажиров:", res3.shape[0])
print(res3)

twentyto40 = df[(df["Age"] >= 20) & (df["Age"] <= 40)]
res4 = twentyto40[twentyto40["Embarked"] == "S"]
print("Задание 4 — количество пассажиров:", res4.shape[0])
print(res4)

statistics = df.groupby(["Pclass", "Sex"]).agg(
    {"PassengerId": "count", "Age": "mean", "Survived": "mean", "Fare": "mean"}
)
statistics["Survived"] = statistics["Survived"] * 100
print(statistics)

port = df.groupby(["Embarked"]).agg(
    {"PassengerId": "count", "Survived": "mean"}
)
port["Survived"] = port["Survived"] * 100
print(port)

clas = df.groupby("Pclass")["Survived"].mean() * 100
otv = clas.idxmax()
print(clas)
print("Класс с наибольшей долей выживших:", otv)

processed_file = BASE_DIR / "titanic_processed.csv"
df.to_csv(processed_file, index=False)
print("Обработанная таблица сохранена")

stats_file = BASE_DIR / "titanic_statistics.csv"
statistics = statistics.reset_index()
statistics.to_csv(stats_file, index=False)
print("Статистика сохранена")

check = pd.read_csv(processed_file)
pd.testing.assert_frame_equal(df.reset_index(drop=True), check, check_exact=False)
print("Данные сохранены правильно")