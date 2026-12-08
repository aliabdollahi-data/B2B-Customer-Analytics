# B2B Customer Intelligence & Analytics

![Python](https://img.shields.io/badge/Python-Analytics-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-Machine%20Learning-F7931E) ![Data](https://img.shields.io/badge/Data-100%25%20Synthetic-blue)

An independent, end-to-end B2B customer analytics portfolio project integrating business intelligence, customer segmentation, scoring, churn classification, economic decision-making and sales opportunity analysis.

## Business objectives

- Understand customer behavior and revenue concentration.
- Identify valuable customers and prioritize retention actions.
- Compare churn classifiers under severe class imbalance.
- Optimize campaign decisions using an illustrative economic objective.
- Prioritize sales opportunities and explore revenue scenarios.

## Dataset

The project uses 10,000 synthetic customers and 12 original features, including the target. No real company or customer data is included. Monetary values are expressed in illustrative monetary units.

| Feature | Description |
|---|---|
| Customer_ID | Unique synthetic identifier |
| Industry | Industry category |
| Tenure_Months | Customer relationship duration |
| Revenue_Previous | Previous-period revenue |
| Revenue_Current | Current-period revenue |
| Active_Users | Number of active users |
| Product_Count | Number of products |
| Outstanding_Debt | Outstanding balance |
| Digital_Engagement | Engagement score between 0 and 1 |
| Complaints | Number of complaints |
| Contract_Remaining | Remaining contract duration |
| Churn | Simulated binary churn label |

Data quality checks reported no missing values, duplicate rows or duplicate customer identifiers.

## Key findings

| Metric | Result |
|---|---:|
| Customers | 10,000 |
| Current revenue | 1,849,009,568 |
| Median customer revenue | 133,856 |
| Aggregate revenue growth | 3.19% |
| Observed synthetic churn rate | 1.93% |
| Revenue share of Premium and Elite customers | 52.41% |

![Revenue distribution](images/01_revenue_distribution.png)

## Methodology

### 1. Exploratory data analysis

Revenue distributions, growth, industry-level churn, correlations and customer-group comparisons were examined. Revenue was right-skewed (skewness 2.713), supporting the use of median alongside mean.

![Correlation matrix](images/05_correlation_matrix.png)

### 2. Customer segmentation

K-Means was evaluated for K=2 through K=10. The highest observed silhouette score was approximately 0.1232 at K=8, indicating weak cluster separation. Two-component PCA explained 32.17% of variance. Rather than presenting weak clusters as definitive customer groups, the project also uses interpretable business rules based on revenue and revenue growth.

| Segment | Customers | Revenue share | Churn rate |
|---|---:|---:|---:|
| Champions | 3,160 | 56.87% | 1.04% |
| At-Risk | 1,840 | 26.08% | 2.93% |
| Growth Potential | 2,374 | 8.39% | 0.93% |
| Low Priority | 2,626 | 8.67% | 3.20% |

![Silhouette analysis](images/08_silhouette_score.png)
![Business segmentation](images/10_business_segmentation.png)

### 3. Customer scoring

A weighted percentile-based scoring approach assigns customers to four business tiers. Weights and boundaries are illustrative, not empirically validated.

| Tier | Customers | Revenue share | Churn rate |
|---|---:|---:|---:|
| Base | 2,571 | 7.18% | 3.58% |
| Growth | 4,855 | 40.41% | 1.71% |
| Premium | 2,479 | 49.32% | 0.73% |
| Elite | 95 | 3.09% | 0.00% |

The segment-tier matrix identifies 335 Premium customers in the At-Risk segment as potential retention priorities. Zero observed churn in Elite does not imply zero future risk.

![Score distribution](images/11_score_distribution.png)
![Customer tiers](images/12_customer_tiers.png)

### 4. Churn classification

A stratified 80/20 split produced 8,000 training and 2,000 test observations, including 39 positive test cases. Logistic Regression and Random Forest used balanced class weights; a majority-class Dummy Classifier served as the baseline.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Average precision |
|---|---:|---:|---:|---:|---:|---:|
| Dummy | 98.05% | 0.00% | 0.00% | 0.000 | 0.50 | 0.02 |
| Logistic Regression | 73.15% | 4.89% | 69.23% | 0.091 | 0.79 | 0.09 |
| Random Forest | 91.50% | 10.78% | 46.15% | 0.175 | 0.74 | 0.07 |

ROC-AUC and average precision are rounded. The majority-class baseline demonstrates why accuracy alone is misleading. Logistic Regression provided stronger observed ranking performance, while Random Forest achieved higher F1 at the default operating point.

![Precision-recall comparison](images/15_precision_recall.png)

### 5. Economic threshold optimization

Five-fold stratified out-of-fold predictions on the training set were used to select F1 and economic thresholds. The illustrative objective is:

`Net benefit = TP × retention success rate × retention benefit − (TP + FP) × contact cost`

Assumptions: contact cost = 100, retention benefit = 5,000, retention success rate = 30%.

| Strategy | Threshold | Contacts | Detected churn | Net benefit |
|---|---:|---:|---:|---:|
| Default | 0.50 | 552 | 27 | -14,700 |
| Validation-best F1 | 0.90 | 18 | 4 | 4,200 |
| Validation-best economic | 0.79 | 105 | 12 | 7,500 |

The economic strategy improved simulated net benefit by 22,200 monetary units relative to the default. These are scenario results, not realized campaign profits. The test set was previously inspected during model comparison, so the results are exploratory rather than a fully independent final validation.

![Economic optimization](images/17_economic_optimization.png)

### 6. Sales opportunities

A heuristic opportunity score combines revenue growth (30%), active users (25%), digital engagement (20%), product headroom (15%) and tenure (10%). The top decile of eligible customers is selected.

| Metric | Result |
|---|---:|
| Eligible customers | 4,541 |
| Target customers | 455 |
| Target current revenue | 175,752,751 |
| Scenario incremental revenue | 2,636,291.26 |

The revenue scenario assumes 15% conversion and 10% uplift among converted customers. Premium customers account for approximately 80.58% of the scenario opportunity. This is a prioritization heuristic, not a validated purchase-probability model.

![Sales opportunities](images/18_upsell_opportunity.png)
![Revenue opportunity](images/19_revenue_opportunity.png)

## Interactive dashboard

The Streamlit application contains six pages:

- Executive Overview
- Customer Segmentation
- Customer Scoring
- Churn Prediction
- Economic Optimization
- Sales Opportunities

It integrates analytical results with interactive filters and economic scenario exploration.

## Repository structure

```text
B2B-Customer-Analytics/
├── data/                       # Synthetic data and analytical outputs
├── images/                     # Analysis visualizations
├── src/
│   ├── generate_data_01.py
│   ├── data_quality_02.py
│   ├── eda.py
│   ├── customer_segmentation.py
│   ├── business_segmentation.py
│   ├── customer_scoring.py
│   ├── churn_prediction.py
│   ├── threshold_optimization.py
│   └── sales_opportunity.py
├── dashboard/
│   └── app.py
├── requirements.txt
└── README.md
```

## Installation and execution

Clone the repository after publication and enter its root directory:

```bash
git clone https://github.com/aliabdollahi-data/B2B-Customer-Analytics.git
cd B2B-Customer-Analytics
python -m venv .venv
```

Activate the environment on Windows CMD with `.venv\Scripts\activate`, or on macOS/Linux with `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

Open `http://localhost:8501` in your browser. The dashboard uses the included analytical outputs. Dependency compatibility in a fresh environment should be verified before deployment.

To regenerate the analysis, run the scripts in the order shown in the repository tree, from the project root. End-to-end reproducibility should be verified in a clean environment.

## Limitations and future work

- All data and churn labels are synthetic; results cannot establish real-world predictive validity or causal relationships.
- Cluster separation is weak, and the two-dimensional PCA view captures only part of the variance.
- Scoring weights, campaign costs, conversion rates and uplift assumptions are illustrative.
- The small positive test class makes performance estimates sensitive to sampling variation.
- Class-weighted model scores are not necessarily calibrated churn probabilities.
- A fresh holdout or nested validation is needed for independent final model evaluation.
- Sales eligibility uses the simulated churn label; operational use would require a known current status or a prediction available at decision time, not a future outcome.
- Product-level purchase data would be required for cross-sell analysis. Campaign experiments would be required to estimate incremental retention and sales effects.

## Author

**Ali Abdollahi** — Data Analyst | Business Intelligence | Customer Analytics

[LinkedIn](https://www.linkedin.com/in/ali-abdollahi-7a5671145/) · [GitHub](https://github.com/aliabdollahi-data)

Independent portfolio project using synthetic data only.
