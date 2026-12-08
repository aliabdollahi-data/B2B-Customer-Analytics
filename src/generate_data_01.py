# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 11:28:44 2026

@author: Academy
"""


import numpy as np
import pandas as pd
from pathlib import Path

# Reproducibility
rng = np.random.default_rng(42)

n = 10000

# Customer characteristics
tenure = rng.integers(1, 145, n)
users = rng.integers(5, 2000, n)
products = rng.integers(1, 7, n)

# Revenue simulation
revenue_previous = np.round(
    rng.lognormal(8, 0.6, n)
    * users / 20
)

growth = np.clip(
    rng.normal(0.03, 0.25, n),
    -0.85, 1.5
)

revenue_current = np.round(
    revenue_previous * (1 + growth)
)

# Customer behavior
engagement = rng.beta(2, 2, n)
complaints = rng.poisson(2, n)
contract = rng.integers(1, 37, n)

debt_ratio = rng.choice(
    [0, 0.1, 0.3, 0.6, 1.2],
    size=n,
    p=[0.5, 0.2, 0.15, 0.1, 0.05]
)

debt = np.round(
    revenue_current * debt_ratio
)

# Simulated future churn probability
logit = (
    -2.0
    - 3.0 * growth
    - 1.5 * engagement
    + 0.35 * complaints
    + 0.8 * debt_ratio
    - 0.02 * tenure
    - 0.04 * contract
    - 0.15 * products
)

probability = 1 / (1 + np.exp(-logit))
churn = rng.binomial(1, probability)

# Create dataset
df = pd.DataFrame({
    "Customer_ID": [
        f"CUST_{i:05d}"
        for i in range(1, n + 1)
    ],
    "Industry": rng.choice(
        [
            "Retail",
            "Banking",
            "Manufacturing",
            "Healthcare",
            "Technology",
            "Education"
        ],
        n
    ),
    "Tenure_Months": tenure,
    "Revenue_Previous": revenue_previous,
    "Revenue_Current": revenue_current,
    "Active_Users": users,
    "Product_Count": products,
    "Outstanding_Debt": debt,
    "Digital_Engagement": engagement.round(3),
    "Complaints": complaints,
    "Contract_Remaining": contract,
    "Churn": churn
})

# Save dataset
output = Path(__file__).resolve().parent / "data"
output.mkdir(exist_ok=True)

file_path = output / "synthetic_b2b_customers.csv"

df.to_csv(file_path, index=False)

# Display summary
print("=" * 50)
print("B2B CUSTOMER ANALYTICS")
print("=" * 50)

print("Total customers:", len(df))
print("Total features:", df.shape[1])
print("Churn rate:", round(df["Churn"].mean() * 100, 2), "%")
print("Missing values:", df.isna().sum().sum())

print("\nDataset preview:")
print(df.head())

print("\nFile saved to:")
print(file_path)
