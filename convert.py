
import pandas as pd
import os

# Original dataset location
input_file = "data/raw/SMSSpamCollection"

# Output CSV location
output_file = "data/raw/sms_dataset.csv"

# Read the original tab-separated dataset
df = pd.read_csv(
    input_file,
    sep="\t",
    header=None,
    names=["label", "message"],
    encoding="utf-8"
)

# Convert labels
df["label"] = df["label"].replace({
    "ham": "ham",
    "spam": "spam"
})

# Save as CSV
df.to_csv(output_file, index=False)

print("SMS dataset converted successfully!")
print("Total messages:", len(df))
print("\nDataset preview:")
print(df.head())

print("\nLabel distribution:")
print(df["label"].value_counts())
