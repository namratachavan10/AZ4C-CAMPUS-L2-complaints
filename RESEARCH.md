# Research note: Customer Complaint Classification

## 1. What I compared

I compared two approaches for classifying customer reviews into complaint themes and sentiment:

- Keyword-based rules
- Multinomial Naive Bayes (Machine Learning)

**How I measured:**

The dataset contained 1,440 reviews:
- 600 labelled reviews
- 840 unlabelled reviews

I used the 600 labelled reviews for the experiment. I divided them into:
- Training dataset: 450 reviews (75%)
- Testing dataset: 150 reviews (25%)

The same training and testing split was used to compare both approaches.

| Approach | Theme accuracy | Sentiment accuracy | Cost per 1,000 reviews (time, money) | Notes |
|---|---:|---:|---|---|
| Keywords and rules | 57.33% | 61.33% | 0.7745 seconds, ₹0 | Simple and easy to understand, but less accurate |
| Trained model (Multinomial Naive Bayes) | 86% | 88% | 0.0642 seconds, ₹0 | More accurate and faster on the test environment |
| AI model | Not tested | Not tested | Not measured | Not included in this experiment |

## 2. Labels

I used only the 600 labelled reviews for training and testing.

The remaining 840 reviews were unlabelled. They were not used to train or evaluate the models in this experiment.

I did not manually add extra labels. The labelled dataset was divided into training and testing sets so that the models could be evaluated on reviews they had not seen during training.

## 3. What I chose and why

I chose Multinomial Naive Bayes because it achieved better accuracy than keyword-based rules for both theme classification and sentiment analysis.

It achieved 86% theme accuracy and 88% sentiment accuracy, while processing 1,000 reviews in approximately 0.0642 seconds in my experiment.

For a business receiving 2,000 reviews per week, this approach offers a good balance of accuracy, speed and cost because it runs locally without an API payment.

## 4. Where it goes wrong

The classifier can still make mistakes in some situations:

1. **Sarcasm:** A review such as "Great, only 90 minutes late" may be difficult to understand because the positive word "great" has a negative meaning in context.

2. **Hinglish:** Reviews containing a mixture of Hindi and English may be difficult to classify correctly because the model depends on patterns learned from the labelled examples.

3. **Multiple complaints:** A review mentioning late delivery, cold food and rude staff may be difficult to classify because the model must identify the customer's main complaint.

These examples show that the model is not perfect and can benefit from more diverse labelled training data.

## 5. One number that shows it works

**86% theme accuracy and 88% sentiment accuracy on 150 unseen test reviews.**

This shows that Multinomial Naive Bayes performed better than the keyword-based approach on the held-out test dataset.