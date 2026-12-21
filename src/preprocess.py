import pandas as pd
import numpy as np
import re

df = pd.read_csv("../data/raw/raw.csv")


#clean the redundant spaces and tabs
text_columns = [
    "Category name",
    "Subcategory name",
    "Product name"
]

for col in text_columns:
    df[col] = (
        df[col]
        .str.replace("\xa0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


#remove the space in price
def clean_price(value):
    if pd.isna(value):
        return np.nan

    value = str(value)
    value = re.sub(r"[\s\xa0]", "", value)

    return pd.to_numeric(value, errors="coerce")


df["Product price"] = df["Product price"].apply(clean_price)


#clean the nutritions
def clean_nutrition(value):
    if pd.isna(value):
        return np.nan

    value = str(value).strip()

    if not value:
        return np.nan

    value = re.sub(r"\s+", "", value)

    if value.startswith("<"):
        value = value[1:]

    value = value.replace("%", "")

    value = value.replace(",", ".")

    if "/" in value:
        try:
            return sum(float(x) for x in value.split("/") if x)
        except ValueError:
            return np.nan

    return pd.to_numeric(value, errors="coerce")

nutrition_columns = [
    "kcal",
    "Proteins",
    "Fats",
    "Carbohydrates"
]

for col in nutrition_columns:
    df[col] = df[col].apply(clean_nutrition)


#fill up brand
def extract_brand(product_name):
    if pd.isna(product_name):
        return None

    match = re.search(r'"([^"]+)"', product_name)

    return match.group(1) if match else None

mask = df["Brand"].isna() | df["Brand"].astype(str).str.strip().eq("")

df.loc[mask, "Brand"] = (
    df.loc[mask, "Product name"]
    .apply(extract_brand)
)


#delete "box" products
df = df[
    ~df["Subcategory name"].str.contains(
        "box",
        case=False,
        na=False
    )
].copy()


#handle duplicates (cuz one instance can have more info than other)
nutrition_columns = [
    "kcal",
    "Proteins",
    "Fats",
    "Carbohydrates"
]

df["nutrition_count"] = df[nutrition_columns].notna().sum(axis=1)

df = (
    df.sort_values("nutrition_count", ascending=False)
    .drop_duplicates(
        subset=["Product name", "Brand"],
        keep="first"
    )
    .drop(columns="nutrition_count")
)


#save
df.to_csv(
    "../data/processed/clean.csv",
    index=False
)