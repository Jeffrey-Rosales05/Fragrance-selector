import pandas as pd
import streamlit as st
import re


def normalize_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9]", "", text)
    return text


def score_fragrance(row, weather, temperature):
    score = 0

    accords = [
        str(row.get("mainaccord1", "")).lower(),
        str(row.get("mainaccord2", "")).lower(),
        str(row.get("mainaccord3", "")).lower(),
        str(row.get("mainaccord4", "")).lower(),
        str(row.get("mainaccord5", "")).lower()
    ]

    if temperature >= 80:
        if "fresh" in accords or "citrus" in accords or "aquatic" in accords:
            score += 3
        if "vanilla" in accords or "warm spicy" in accords or "amber" in accords:
            score -= 2

    elif temperature >= 65:
        if "fresh" in accords or "aromatic" in accords or "woody" in accords:
            score += 2
        if "sweet" in accords or "fruity" in accords:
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

    if weather == "cloudy":
        if "woody" in accords or "aromatic" in accords or "fresh" in accords:
            score += 1

    if weather == "cold":
        if "sweet" in accords or "amber" in accords or "warm spicy" in accords or "vanilla" in accords:
            score += 2

    if weather == "hot":
        if "fresh" in accords or "aquatic" in accords or "citrus" in accords:
            score += 2
        if "sweet" in accords or "amber" in accords:
            score -= 2

    return score


@st.cache_data
def load_data():
    df = pd.read_csv("fra_cleaned.csv", sep=";", encoding="latin1")
    df = df.dropna(subset=["Perfume"])
    df = df.drop_duplicates(subset=["Perfume"])
    df = df.reset_index(drop=True)

    df["Brand"] = df["Brand"].fillna("")
    df["Perfume"] = df["Perfume"].fillna("")

    df["Display_Name"] = df["Brand"] + " - " + df["Perfume"]
    df["Perfume_Normalized"] = df["Perfume"].apply(normalize_text)
    df["Brand_Perfume"] = df["Brand"] + " " + df["Perfume"]
    df["Brand_Perfume_Normalized"] = df["Brand_Perfume"].apply(normalize_text)

    return df


df = load_data()

st.title("Cologne Selector Program")
st.write("Pick fragrances from your collection and get a recommendation based on weather and temperature.")

weather = st.selectbox(
    "Select weather",
    ["sunny", "rainy", "cloudy", "cold", "hot"]
)

temperature = st.number_input(
    "Enter temperature in Fahrenheit",
    min_value=0.0,
    max_value=120.0,
    value=70.0,
    step=1.0
)

fragrance_options = sorted(df["Display_Name"].tolist())

selected_fragrances = st.multiselect(
    "Add fragrances to your collection",
    options=fragrance_options
)

if st.button("Get Recommendation"):
    if not selected_fragrances:
        st.warning("Please add at least one fragrance.")
    else:
        recommendations = []

        for display_name in selected_fragrances:
            row = df[df["Display_Name"] == display_name].iloc[0]
            score = score_fragrance(row, weather, temperature)
            recommendations.append((display_name, score, row))

        recommendations.sort(key=lambda x: x[1], reverse=True)

        best_name, best_score, best_row = recommendations[0]

        st.subheader("Best recommendation for today")
        st.success(f"{best_name} | Score: {best_score}")

        st.write("**Top notes:**", best_row.get("Top", "N/A"))
        st.write("**Middle notes:**", best_row.get("Middle", "N/A"))
        st.write("**Base notes:**", best_row.get("Base", "N/A"))

        accords = [
            best_row.get("mainaccord1", ""),
            best_row.get("mainaccord2", ""),
            best_row.get("mainaccord3", ""),
            best_row.get("mainaccord4", ""),
            best_row.get("mainaccord5", "")
        ]
        accords = [a for a in accords if str(a).strip() and str(a).lower() != "nan"]

        st.write("**Main accords:**", ", ".join(map(str, accords)) if accords else "N/A")

        st.subheader("All ranked results")
        ranked_rows = []
        for name, score, row in recommendations:
            ranked_rows.append({
                "Fragrance": name,
                "Score": score,
                "Top Notes": row.get("Top", "N/A"),
                "Middle Notes": row.get("Middle", "N/A"),
                "Base Notes": row.get("Base", "N/A")
            })

        st.dataframe(pd.DataFrame(ranked_rows), use_container_width=True)