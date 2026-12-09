
import pandas as pd

file = "postings.csv"
newfile = "post_edit_trimmed.csv"

df = pd.read_csv(file)

df = df.dropna(subset=["formatted_experience_level"])
df = df.dropna(subset=["skills_desc"])

df = df[
    df["formatted_experience_level"].astype(str).str.strip() != ""
]

df = df[
    ~df["skills_desc"].astype(str).str.strip().str.match(
        r"^pi[a-zA-Z0-9-]+$",
        case=False
    )
].copy()
#df = df.head(300).copy()

wanted_columns = [
    "job_id",
    "company_name",
    "title",
    "description",
    "location",
    "formatted_experience_level",
    "skills_desc"
]

df = df[wanted_columns].copy()

df = df.replace(r'^\s*$', pd.NA, regex=True)
df = df.fillna("Unspecified")

text_columns = df.select_dtypes(
    include=["object", "string"]
).columns

# df[text_columns] = df[text_columns].apply(
#     lambda col: col.str.lower()
# )

df.to_csv(newfile, index=False)

df = pd.read_csv(newfile)

print(df.iloc[0])
print("Remaining rows:", len(df))
