# Fairness Audit Findings

The model was evaluated on the unseen test set at the locked threshold of 0.10. We audited the model's performance across Gender and Age Bands to ensure it does not systematically fail for specific groups.

## 1. Gender Audit

| Group  | Count | Actual Leavers | Precision | Recall |
| :----- | :---- | :------------- | :-------- | :----- |
| Female | 116   | 16             | 0.255     | 0.750  |
| Male   | 178   | 31             | 0.318     | 0.871  |

**Finding:** The model performs reasonably well across genders. There is a slight disparity in recall (females 75%, males 87%), meaning the model misses slightly more female leavers than male leavers. However, the gap is not severe.

## 2. Age Band Audit

| Age Band | Count | Actual Leavers | Precision | Recall    |
| :------- | :---- | :------------- | :-------- | :-------- |
| <30      | 77    | 18             | 0.356     | 0.889     |
| 30-50    | 189   | 23             | 0.256     | 0.913     |
| >50      | 28    | 6              | 0.400     | **0.333** |

**Finding (Critical):** There is a severe disparity in recall for employees over the age of 50. The model successfully identifies over 88% of leavers under 50, but only **33% (2 out of 6)** of leavers over 50. 

**Mitigation / Next Steps:** This is likely due to the small sample size of older employees in the training data, causing the model to under-fit this demographic. In a production setting, this would require targeted data collection and potentially a group-specific calibration model to ensure older employees are not ignored by HR retention efforts.