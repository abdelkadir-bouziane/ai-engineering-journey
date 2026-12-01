# Chapter 5: How Machines Learn: Machine Learning Fundamentals

Chapter 1 described machine learning as learning rules from data instead of writing them. This chapter makes that idea precise. It explains what a learning system is made of, which kinds of problems it can solve, and, above all, the central challenge of the whole field: **generalization**, the ability to perform well on data the model has never seen.

These ideas are not specific to classical machine learning. The same concepts of training and test data, overfitting, bias and variance, baselines and evaluation discipline apply to deep learning, to fine-tuning language models, and to evaluating LLM applications. Engineers who skip them build systems that look excellent in development and disappoint in production. Engineers who master them can tell, from a few numbers, whether a model is ready, what is wrong with it, and what to try next.

## 5.1 What It Means for a Machine to Learn

A classic definition, from Tom Mitchell's 1997 textbook *Machine Learning*, is still the clearest: a computer program is said to learn from **experience E** with respect to some **task T** and **performance measure P**, if its performance at T, as measured by P, improves with experience E.

The definition forces you to name three things, and naming them is the first step of every machine learning project:

| Element | Spam filter | Churn prediction |
|---|---|---|
| Task T | Classify an email as spam or not | Predict which customers will cancel next quarter |
| Experience E | Emails labeled by users | Past customers and whether they cancelled |
| Performance P | Share of spam caught, false alarms | How well the predicted risk ranks real churners |

If you cannot write down T, E and P for a problem, the problem is not ready for machine learning. Vague goals ("use AI to reduce churn") must first be turned into a precise task, a source of data, and a measurable criterion.

## 5.2 The Ingredients of a Learning System

Every supervised learning system, from linear regression to a large language model, is assembled from the same five ingredients.

**Data.** A set of **examples** (also called samples, instances or observations). Each example is described by **features** (also called inputs, predictors or independent variables), and, in supervised learning, has a **label** or **target**: the correct answer. In code, features form the matrix `X` (one row per example) and labels form the vector `y`.

**A model.** A function with adjustable **parameters** that maps features to a prediction. A linear model computes a weighted sum of the features; a decision tree asks a sequence of questions; a neural network composes many weighted sums and non-linear functions. The **model family** (all linear functions, all trees of depth 5) defines what the model *can* represent. The parameter values pick one specific function from that family.

**A loss function.** A number that measures how wrong a prediction is compared with the label: the squared difference for a price, the cross-entropy for a probability (Chapter 4). The average loss over a dataset is the quantity that training reduces.

**An optimization algorithm.** The procedure that searches for parameter values with a low loss on the training data. For many models it is gradient descent; decision trees use a greedy search over possible splits; some linear models have an exact formula.

**An evaluation procedure.** A way to measure, on data that was not used for training, how well the trained model performs on the metric that matters for the task. This last ingredient is the one most often neglected, and the one that decides whether everything else was worth it.

The process of finding good parameters is called **training** or **fitting**. Using a trained model to make predictions on new data is called **inference** or **prediction**.

## 5.3 Data: The Most Important Ingredient

Of the five ingredients, data has by far the largest influence on results. Better data usually beats a better algorithm. Four properties matter.

**Quantity.** More examples reduce variance (section 5.8) and let models capture finer patterns. What counts, however, is often the number of examples of the **rarest important case**. A churn dataset with 100,000 customers but only 60 churners gives a model very little to learn about churners, whatever its size. As a rough intuition, a model needs at least hundreds of examples of each class it must recognize, and more for every additional pattern you hope it will capture.

**Label quality.** Labels come from people or from business processes, and both make mistakes. Two support agents may classify the same ticket differently; a "churn" label may be recorded late or not at all. Labels can also be ambiguous by definition: does a customer who downgrades to a cheaper plan count as churn? Who stops paying but does not cancel? A precise, written **label definition** is part of the problem framing. Label noise sets a ceiling on achievable performance: a model cannot be more consistent than the labels it learns from.

**Representativeness.** The training data must look like the data the model will face. **Sampling bias** occurs when the way data was collected makes it unrepresentative. A model trained only on customers who answered a satisfaction survey learns about a population that is happier than average, as you saw with the Week 1 data. A credit model trained only on loans that were approved has never seen how rejected applicants would have behaved. Always ask which examples are missing from your data, and why.

**Feedback loops.** Once deployed, a model can change the data it will later be trained on. If a churn model triggers retention offers, the customers it flags become less likely to churn, and the next training set suggests they were never at risk. Recommendation systems that only show what they already predict to be popular reinforce their own predictions. Feedback loops are not always avoidable, but they must be anticipated, for example by keeping a small random control group that does not receive the intervention.

## 5.4 Types of Machine Learning Problems

Chapter 1 introduced supervised, unsupervised, self-supervised and reinforcement learning. Within supervised learning, the type of the label decides the type of problem.

**Regression** predicts a number: a price, a duration, a demand, a temperature. The model outputs a continuous value, and the loss measures how far it is from the truth.

**Classification** predicts a category. In **binary classification** there are two classes (churn or not, fraud or not); in **multiclass classification** there are several mutually exclusive classes (the category of a support ticket); in **multilabel classification** an example can have several labels at once (the topics of an article). Most classifiers output a probability for each class and then apply a decision rule, such as "predict churn if the probability is above 0.5". The choice of that threshold is a business decision, not a mathematical one (Chapter 7).

**Ranking** orders items by relevance: search results, recommendations, retrieved documents in a RAG system. It is closely related to classification, but what matters is the order, not the exact scores.

Unsupervised learning has its own families. **Clustering** groups similar examples without labels, for example to find customer segments. **Dimensionality reduction** compresses many features into a few, to visualize data or remove noise. **Anomaly detection** finds unusual examples, such as fraudulent transactions or failing machines.

A single product often combines several types. A support platform might classify tickets by category (multiclass), predict resolution time (regression), rank knowledge-base articles (ranking) and flag unusual spikes of tickets (anomaly detection).

## 5.5 Generalization: The Real Goal

A model that memorizes its training data perfectly is useless if it fails on new data. What we care about is the error on future examples that the model has never seen, called the **generalization error**. The error on the training data, the **training error**, is only an optimistic estimate of it, often wildly optimistic.

Generalization is possible only under an assumption: the future examples must come from the **same distribution** as the training examples. If you train a churn model on customers from 2025, it will work on customers from 2026 only to the extent that customer behavior has not fundamentally changed. Statisticians call this the **i.i.d. assumption**: examples are *independent* and *identically distributed*. Real data violates it in many ways: seasons change, products evolve, a pandemic changes behavior, a competitor launches a cheaper offer. The resulting **distribution shift** is one of the main reasons models degrade in production, and monitoring it is part of MLOps (Chapter 36).

## 5.6 Training, Validation and Test Sets

Because the training error is optimistic, you must measure performance on data the model did not see during training. The standard approach divides the available labeled data into three parts with distinct roles.

The **training set** is used to fit the model's parameters.

The **validation set** is used to make choices: which model family, which features, which hyperparameters (such as a tree's maximum depth or a regularization strength). Every time you look at validation results and change something, you use the validation set to guide your decisions.

The **test set** is used **once**, at the end, to estimate the performance of the final, chosen model. It must not influence any decision. If you look at test results, change the model and look again, the test set silently becomes a second validation set, and its estimate becomes optimistic.

```text
 all labeled data
 +----------------------------+----------+----------+
 | training (e.g. 60-70%)     | valid.   | test     |
 | fit parameters             | choose   | final    |
 |                            | settings | estimate |
 +----------------------------+----------+----------+
```

Typical proportions are 60-80% for training and the rest split between validation and test, but the right sizes depend on how much data you have. When data is scarce, **cross-validation** (Chapter 7) replaces the single validation set by rotating the validation role across several parts of the training data.

Three details make the difference between honest and misleading splits:

- **Stratification.** For classification, especially with rare classes, split so that each part keeps the same proportion of each class. A test set with by chance very few churners gives an unreliable estimate.
- **Time.** If the model will predict the future, split by time: train on the past, validate and test on more recent data. A random split lets the model learn from examples that happened *after* the ones it is tested on, an unrealistic advantage.
- **Groups.** If several examples come from the same entity (several tickets from one customer, several images of one patient), keep each entity entirely in one part. Otherwise the model can recognize the entity rather than learn the pattern, and the test score is inflated.

## 5.7 Overfitting and Underfitting

### Model capacity

The **capacity** (or complexity) of a model family is its ability to represent complicated functions. A straight line has low capacity. A polynomial of degree 15 or a very deep decision tree has high capacity: it can bend to pass through almost any set of points.

### Two failure modes

A model **underfits** when it is too simple to capture the real pattern: it performs badly on the training data and on new data. A straight line fitted to a curved relationship underfits.

A model **overfits** when it captures not only the real pattern but also the noise and the accidental details of the training sample. It performs very well on the training data and badly on new data. A decision tree allowed to grow until every leaf contains a single training example overfits: it has memorized the training set.

```text
 capacity:    low  ------>  medium  ------>  high
 training:    high error    lower error      very low
 validation:  high error    LOWEST error     high again
 diagnosis:   underfitting  good fit         overfitting
```

The schematic shows the typical behavior. As capacity increases, training error keeps going down. Validation error first goes down (the model captures more of the real pattern), then goes back up (the model starts fitting noise). The best model is the one with the lowest validation error, usually somewhere in the middle. Plotted on a chart, validation error draws a U-shaped curve while training error keeps falling.

### Recognizing them

The symptoms are easy to read once you compare training and validation performance:

| Training error | Validation error | Diagnosis | Typical remedies |
|---|---|---|---|
| High | High | Underfitting | More capacity, better features, less regularization |
| Low | Much higher | Overfitting | More data, more regularization, simpler model |
| Low | Close to training | Good fit | Check on the test set, then ship |

## 5.8 The Bias-Variance Trade-off

The tension between underfitting and overfitting has a classic explanation. The expected error of a model on new data can be decomposed into three parts.

**Bias** is the error caused by wrong assumptions in the model family: a linear model cannot represent a curve, whatever the data. High bias means underfitting.

**Variance** is the error caused by sensitivity to the particular training sample: if you trained the same model on a different sample of the same size, how much would its predictions change? A very deep tree has high variance: small changes in the data produce a very different tree. High variance means overfitting.

**Irreducible error** (or noise) is the part of the target that no model could predict from the available features. If two customers have identical features but one churns and the other does not, no model can predict both correctly.

A useful image is a dartboard. Each throw is a model trained on a different sample. High bias means the throws cluster away from the bullseye. High variance means they are scattered. You want throws that are both centered and tight, but reducing one often increases the other: simpler models have more bias and less variance; more complex models have less bias and more variance.

The trade-off is shifted by several levers:

- **More training data** reduces variance without increasing bias. It is often the most effective improvement, which is why data collection matters so much.
- **Regularization** (next section) reduces variance at the cost of a little bias.
- **Better features** can reduce bias without much increase in variance.
- **Ensembles** of many models (Chapter 6) reduce variance by averaging.

> **Note:** very large neural networks behave in a way that the classic picture does not fully describe. Beyond a certain size, test error can decrease again even though the model can fit its training data perfectly, a phenomenon called **double descent**. The practical lessons of this chapter (hold out data, compare training and validation error, regularize) remain valid for all models.

## 5.9 Regularization

**Regularization** is any technique that reduces overfitting by discouraging excessive complexity. The most common form adds a **penalty** to the loss function that grows with the size of the parameters:

```text
total loss = data loss + strength * penalty(parameters)
```

The model must now balance fitting the data against keeping its parameters small. Small parameters produce smoother, simpler functions that are less able to fit noise. The **strength** of the penalty is a hyperparameter chosen on the validation set. Chapter 6 describes the two classic penalties: **L2** (the sum of squared parameters, used by Ridge regression), which shrinks all parameters, and **L1** (the sum of absolute values, used by Lasso), which pushes some parameters exactly to zero and so selects features.

Other techniques also regularize. Limiting the depth of a tree or the minimum number of examples in a leaf restricts capacity. **Early stopping** ends training when validation error stops improving. In neural networks, **dropout** randomly disables parts of the network during training (Chapter 9). Averaging many models in an ensemble is also a powerful regularizer.

## 5.10 Baselines and the Machine Learning Workflow

### Always start with a baseline

A **baseline** is the simplest reasonable solution, used as a reference: predicting the most frequent class, predicting the average value, a simple rule written by a domain expert, or last year's value. A model is only useful if it beats the baseline by a margin that matters for the business.

Baselines protect against embarrassing mistakes. If 95% of customers do not churn, a model with 95% accuracy may be doing nothing more than predicting "no churn" for everyone. Comparing with the majority-class baseline reveals it immediately. Baselines also calibrate expectations: if a simple rule already captures most of the value, a complex model may not be worth its cost.

### The workflow

A machine learning project follows a workflow that resembles the AI feature lifecycle of Chapter 1:

```text
 1. Frame the problem: T, E, P and the business goal
 2. Collect and understand the data (EDA)
 3. Split the data (train / validation / test)
 4. Build a baseline
 5. Prepare features (in a pipeline)
 6. Train candidate models
 7. Evaluate on validation data; analyze errors
 8. Iterate on features, models, hyperparameters
 9. Evaluate the final model once on the test set
10. Deploy, monitor, and retrain when data shifts
```

Experienced practitioners spend most of their time on steps 1, 2, 5 and 7: framing, data, features and error analysis. The choice of algorithm usually matters less than the quality of the data and the features. A famous result, the **no free lunch theorem**, states that no learning algorithm is best for every problem; what works depends on the data. This is why the workflow is iterative and empirical: you try, measure and compare.

## 5.11 A Worked Example: Predicting Churn

The ideas of this chapter fit together in a single project. The numbers below are illustrative, chosen to show the reasoning; this week's lessons work through the same steps on a real dataset.

**Framing.** A software company loses customers every quarter. Its retention team can call 500 customers per quarter. The task: rank current customers by their risk of cancelling in the next 90 days, so the team calls the riskiest ones. The experience: last year's customers, with what they did before a reference date and whether they cancelled in the 90 days after it. The performance measure: among the 500 customers ranked highest, how many actually churn (a metric called **precision at k**), together with ROC AUC to compare models overall (Chapter 7).

**Label definition.** "Churn" means that the subscription was cancelled within 90 days after the reference date. Downgrades do not count. Every feature is computed from data available **before** the reference date; anything recorded afterwards is excluded, because it would not exist at prediction time.

**Splitting.** The company will use the model to predict the future, so the split follows time: reference dates in the first three quarters of the year form the training and validation data, and the last quarter is the test set, untouched until the end.

**Baselines.** Suppose 16% of customers churn. Calling 500 random customers would reach about 80 churners. A simple rule written with the retention team, "monthly billing and fewer than five logins last month", might reach 150. Any model must beat both.

**Models.** A regularized logistic regression is trained first: fast, interpretable, and a check that the features carry signal. Gradient boosting comes next. Suppose that, on validation data, logistic regression reaches 190 churners among its top 500 and gradient boosting reaches 230. Both beat the rule; boosting wins clearly.

**Diagnosis.** Gradient boosting scores much better on training data than on validation data, so its trees are made shallower and early stopping is used; the gap closes without losing validation performance. Error analysis by segment shows that customers in their first two months are poorly predicted: the model knows little about them. A new feature, "completed onboarding", helps this segment.

**Test and decision.** The final model is evaluated once on the last quarter and reaches, say, 220 churners in its top 500: slightly lower than on validation, as expected after tuning, and still far above the rule. The team decides that the gain is worth deploying, plans to monitor precision at 500 every quarter, and keeps 10% of high-risk customers as an uncalled control group to measure the real effect of the calls and to avoid the feedback loop described in section 5.3.

## 5.12 Classical Machine Learning in the Age of LLMs

If large language models can do so much, why learn classical machine learning? Because for many problems it is still the best tool, and because LLM-based systems are full of classical components.

For **structured, tabular data** (rows of customers, transactions, sensor readings), tree-based ensembles such as gradient boosting remain the state of the art. Research has repeatedly found them competitive with, or better than, deep learning on typical tabular datasets, for example the 2022 study *Why do tree-based models still outperform deep learning on tabular data?* by Grinsztajn, Oyallon and Varoquaux. They are also fast to train, cheap to run, and easier to explain.

**Cost and latency** also favor classical models. A gradient boosting model predicts in microseconds on a CPU; an LLM call takes hundreds of milliseconds and costs money per request. For a decision taken millions of times a day, the difference is decisive.

Classical methods also appear **inside** LLM systems. A RAG system ranks documents with similarity scores and often with a learned reranker (Chapters 17 and 19). An LLM application may route requests with a small classifier (Chapter 31). Embeddings produced by language models are frequently fed to a logistic regression or a gradient boosting model, combining the language understanding of the first with the efficiency of the second. And the evaluation of every LLM system relies on the concepts of this chapter: held-out data, metrics, baselines and honest comparisons.

## Key Takeaways

- A learning problem is defined by a task, experience (data) and a performance measure; if you cannot name all three, the problem is not ready for machine learning.
- Every supervised system combines data, a model with parameters, a loss function, an optimization algorithm and an evaluation procedure.
- Regression predicts numbers, classification predicts categories (binary, multiclass, multilabel), ranking orders items; clustering, dimensionality reduction and anomaly detection are unsupervised.
- The goal is generalization to new data from the same distribution; distribution shift breaks that assumption in production.
- Training data fits parameters, validation data guides choices, and the test set is used once for the final estimate; split with stratification, by time and by groups when relevant.
- Underfitting shows as high training and validation error; overfitting as low training error and much higher validation error.
- Bias comes from wrong assumptions, variance from sensitivity to the training sample; more data, regularization, better features and ensembles shift the trade-off.
- Always compare with a simple baseline; the workflow is iterative, and data and features usually matter more than the choice of algorithm.
- For tabular data, classical models such as gradient boosting are often the best choice, and classical concepts remain essential inside LLM systems.
