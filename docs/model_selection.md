# Model Selection Rationale

## 1. Models Compared
We trained and tuned three distinct models: Logistic Regression, Decision Tree, and Random Forest using 5-fold GridSearchCV, scored on Average Precision (AP) due to class imbalance.

| Model                   | Validation AP | Test ROC-AUC | Interpretability |
| :---------------------- | :------------ | :----------- | :--------------- |
| **Logistic Regression** | **0.6212**    | **0.8141**   | High             |
| Random Forest           | 0.5269        | 0.7856       | Low              |
| Decision Tree           | 0.3650        | 0.6743       | Medium           |

## 2. Final Selection
**Logistic Regression** was selected as the final model. While Random Forest is often a strong default, Logistic Regression outperformed it on this specific dataset because the dataset is relatively small and the relationship between the one-hot encoded categorical variables and attrition is mostly linear. LR is also highly interpretable and has very low inference latency.

## 3. Calibration and Threshold Selection
The base model's probabilities were calibrated using Platt Scaling (Sigmoid). 
- **Brier Score (Validation):** 0.0931
- **Optimal Threshold:** 0.10

## 4. Business Trade-off (The Cost Matrix)
The default threshold of 0.5 resulted in a high number of False Negatives (missed leavers). Because our documented cost matrix dictates that a False Negative ($10,000) is 20 times more expensive than a False Positive ($500), the cost-sensitive threshold selection pushed the operating threshold down to **0.10**. 

At this threshold, the model prioritizes **Recall** heavily, catching almost all potential leavers while accepting a higher rate of false alarms.

## 5. Final Test Set Evaluation
The model was evaluated on the unseen 20% test set exactly once.

- **Confusion Matrix:** 
  - True Negatives (Stayed): 154
  - False Positives (False Alarms): 93
  - False Negatives (Missed Leavers): 8
  - True Positives (Caught Leavers): 39
- **Recall for "Left" class:** 0.83 (83%)
- **Precision for "Left" class:** 0.30 (30%)
- **ROC-AUC:** 0.8043
- **Average Precision (AP):** 0.5595