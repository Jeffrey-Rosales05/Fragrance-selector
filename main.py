import pandas as pd
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
import re

def normalize_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9]', '', text)
    return text

# load dataset
df = pd.read_csv("fra_cleaned.csv", sep=";", encoding="latin1")
df = df.dropna(subset=["Perfume"])
df = df.drop_duplicates(subset=["Perfume"])
df = df.reset_index(drop=True)

# normalized search columns
df["Perfume_Normalized"] = df["Perfume"].apply(normalize_text)
df["Brand_Perfume"] = df["Brand"].fillna('') + " " + df["Perfume"].fillna('')
df["Brand_Perfume_Normalized"] = df["Brand_Perfume"].apply(normalize_text)

# autocomplete list
fragrance_names = sorted(df["Perfume"].tolist())
fragrance_completer = WordCompleter(fragrance_names, ignore_case=True)

# weather info
weather = input("Enter weather (sunny, rainy, cloudy, cold, hot): ").strip().lower()
temperature = float(input("Enter temperature in Fahrenheit: "))

# user collection
collection = []

print("\nAdd fragrances to your collection.")
print("Type done when finished.\n")

while True:
    choice = prompt("Add fragrance: ", completer=fragrance_completer).strip()

    if choice.lower() == "done":
        break

    normalized_choice = normalize_text(choice)

    match = df[
        df["Perfume_Normalized"].str.contains(normalized_choice, na=False) |
        df["Brand_Perfume_Normalized"].str.contains(normalized_choice, na=False)
    ]

    if not match.empty:
        real_name = match.iloc[0]["Perfume"]
        if real_name not in collection:
            collection.append(real_name)
            print(f"Added: {real_name}")
        else:
            print("That fragrance is already in your collection.")
    else:
        print("Fragrance not found. Try again.")

def score_fragrance(row, weather, temperature):
    score = 0

    accords = [
        str(row["mainaccord1"]).lower(),
        str(row["mainaccord2"]).lower(),
        str(row["mainaccord3"]).lower(),
        str(row["mainaccord4"]).lower(),
        str(row["mainaccord5"]).lower()
    ]

    if temperature >= 80:
        if "fresh" in accords or "citrus" in accords or "aquatic" in accords:
            score += 3
        if "vanilla" in accords or "warm spicy" in accords:
            score -= 2

    elif temperature >= 65:
        if "fresh" in accords or "aromatic" in accords or "woody" in accords:
            score += 2
        if "sweet" in accords:
            score += 1

    else:
        if "vanilla" in accords or "warm spicy" in accords or "amber" in accords or "sweet" in accords:
            score += 3
        if "aquatic" in accords or "citrus" in accords:
            score -= 1

    if weather == "rainy":
        if "woody" in accords or "amber" in accords or "warm spicy" in accords:
            score += 2

    if weather == "sunny":
        if "fresh" in accords or "citrus" in accords or "aromatic" in accords:
            score += 2

    return score

# score only fragrances in user's collection
recommendations = []

for fragrance in collection:
    row = df[df["Perfume"] == fragrance].iloc[0]
    score = score_fragrance(row, weather, temperature)
    recommendations.append((fragrance, score))

# sort highest first
recommendations.sort(key=lambda x: x[1], reverse=True)

print("\nBest recommendation for today:")
if recommendations:
    print(recommendations[0][0], "- Score:", recommendations[0][1])
else:
    print("No fragrances were added.")