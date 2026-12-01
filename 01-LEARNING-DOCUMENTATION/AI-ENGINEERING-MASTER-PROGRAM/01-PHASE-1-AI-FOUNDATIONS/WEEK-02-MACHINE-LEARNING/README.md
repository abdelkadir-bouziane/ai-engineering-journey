# Week 2: Machine Learning Fundamentals

| | |
|---|---|
| **Phase** | 1 - AI, Machine Learning and Deep Learning Foundations |
| **Time** | 21.5 hours (18-24 hours) |
| **Ebook** | Chapters 4-7 |
| **Main deliverables** | *bank-campaign* (an end-to-end prediction project on real bank marketing data) and a model comparison report on Inside Airbnb prices |

## Why This Week Matters

Large language models did not replace classical machine learning; they sit on top of the same ideas. Every concept of this week returns later: train, validation and test sets become LLM evaluation sets (Week 13); leakage becomes test questions that slipped into a prompt or a fine-tuning set; precision and recall measure retrieval in RAG systems; embeddings are vectors compared with the dot product of Chapter 4; and fine-tuning is gradient descent on a very large model. And many production problems (churn, fraud, pricing, routing) are still solved better, faster and more cheaply with a gradient boosting model than with an LLM.

The week has one central theme: **evaluating models honestly**. You will learn the algorithms, but most of the lessons are about the decisions around them: which columns may be used, how to split, which metric matches the use, how to compare two models fairly, and how to tell whether a score is real. The mini-project ends with a reality check on real data that shows how a respectable test score can hide what a model really does.

## Learning Objectives

By the end of the week, you will be able to:

1. Explain the mathematics that models rely on: vectors and dot products, matrix products, gradients, gradient descent, probability, likelihood and cross-entropy.
2. Run the complete scikit-learn workflow: split, baseline, pipeline, cross-validation, final test, saved model.
3. Train, regularize and interpret linear and logistic regression, decision trees, SVMs, random forests and gradient boosting.
4. Segment data with K-Means, choose the number of clusters, and check the stability of a clustering.
5. Engineer features from domain knowledge and build leak-free preprocessing pipelines with `ColumnTransformer`.
6. Detect and demonstrate target leakage, train-test contamination and temporal drift.
7. Choose metrics for imbalanced problems, tune hyperparameters, compare models with paired comparisons, choose thresholds from business costs, and check calibration.
8. Write a model comparison report that states what a model can and cannot do.

## Prerequisites

- Week 1 completed, in particular NumPy (Lesson 1.5) and pandas (Lessons 1.6 and 1.7).
- Your Week 1 Inside Airbnb cleaning code (used again in the assignment).
- No prior machine learning knowledge: Chapters 4 to 7 teach it from the beginning.

## Theory: Read First

| Chapter | Sections | Reading time | Source |
|---|---|---|---|
| Chapter 4: The Mathematics Behind Machine Learning | All | 1 h 15 min | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch04-the-mathematics-behind-machine-learning.md) |
| Chapter 5: How Machines Learn: Machine Learning Fundamentals | All | 1 h | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch05-machine-learning-fundamentals.md) |
| Chapter 6: Classical Machine Learning Algorithms | All, in two halves (Days 2 and 3) | 1 h 15 min | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch06-classical-machine-learning-algorithms.md) |
| Chapter 7: Features, Evaluation and Model Selection | All | 1 h | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch07-features-evaluation-and-model-selection.md) |

Chapter 4 is the most demanding chapter of Phase 1. Read it slowly, with paper; you do not need to memorize formulas, only to understand what each idea is for. If some of it feels unfamiliar, the [mathematics refresher exercises](../../09-REFERENCE-MATERIAL/math-refresher-exercises.md) (optional, about 90 minutes) practice every section with NumPy.

## Lessons

| # | Lesson | Time | You will build |
|---|---|---|---|
| 2.1 | [The Machine Learning Workflow with Scikit-learn](lessons/01-ml-workflow-with-scikit-learn.md) | 60 min | A baseline, a linear model and gradient boosting on California housing, evaluated and saved |
| 2.2 | [Regression: Linear Models and Regularization](lessons/02-regression-models.md) | 60 min | Residual analysis, polynomial features, Ridge and Lasso, a validation curve |
| 2.3 | [Classification: Logistic Regression, Decision Trees and SVMs](lessons/03-classification-models.md) | 60 min | A churn classifier, a cost-based threshold, odds ratios, trees and an SVM |
| 2.4 | [Ensembles: Random Forest and Gradient Boosting](lessons/04-ensemble-methods.md) | 60 min | Forests, boosting with early stopping, a cross-validated comparison, permutation importance |
| 2.5 | [Unsupervised Learning: K-Means Clustering](lessons/05-clustering-with-kmeans.md) | 60 min | Customer segments, chosen, profiled, visualized with PCA and tested for stability |
| 2.6 | [Feature Engineering and Preprocessing Pipelines](lessons/06-feature-engineering-pipelines.md) | 60 min | Engineered features, a complete pipeline, leakage and contamination demonstrated |
| 2.7 | [Model Evaluation, Cross-Validation and Model Selection](lessons/07-evaluation-and-model-selection.md) | 75 min | Multi-metric cross-validation, random search, paired comparison, learning curves, a tuned threshold, a calibration check |

All lesson code runs as shown: the outputs in the lessons are real. Runnable scripts and the churn data are in [code/](code/README.md).

## Practical Work

| Item | Level | Time | Link |
|---|---|---|---|
| Exercises 2.1.1, 2.3.1, 2.4.1, 2.6.1, 2.7.1 | Core | 2.5 h | [exercises.md](exercises.md) |
| 10 other exercises | Stretch | optional | [exercises.md](exercises.md) |
| Mini-project: *bank-campaign* (UCI Bank Marketing) | Core | 2.5 h | [mini-project.md](mini-project.md) |
| Assignment: which model prices a listing best? (Inside Airbnb) | Core | 2 h | [assignment.md](assignment.md) |
| Weekly assessment | Core | 1.5 h | [assessment.md](assessment.md) |
| Interview questions | Practice | 20 min | [interview-questions.md](interview-questions.md) |
| Mathematics refresher exercises | Optional | 1.5 h | [math-refresher-exercises.md](../../09-REFERENCE-MATERIAL/math-refresher-exercises.md) |

Solutions: [07-EXERCISE-SOLUTIONS/WEEK-02](../../07-EXERCISE-SOLUTIONS/WEEK-02/) (exercise solutions, knowledge-check answers, assessment answers, mini-project and assignment reference notes, mathematics refresher solutions, and tested code).

## How to Study This Week

The day-by-day plan is in [STUDY-PLAN.md](../../STUDY-PLAN.md#week-2-machine-learning-fundamentals). In short:

1. **Day 1:** read Chapters 4 and 5 on your Kindle, then do Lesson 2.1.
2. **Days 2-4:** read Chapter 6 (in two halves) and Chapter 7, one block each morning; then do the lessons in order and the Core exercises planned for each day.
3. **Day 5:** finish the Core exercises, then build *bank-campaign* up to the reality check (M6).
4. **Day 6:** write the mini-project report, do the assignment, take the assessment in one sitting, and update the progress tracker.

Copy the [code](code/README.md) folder into `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/lesson-code/` and type the lesson code yourself; use the provided scripts to compare when something does not work. Write your exercise answers in the same folder, so that they can import `churn_data.py`.

> **Note on versions:** the lessons were run with scikit-learn 1.9.1, pandas 3.1 and NumPy 2.5 (December 2026). Recent scikit-learn versions changed APIs that many tutorials still use: `root_mean_squared_error` replaced `mean_squared_error(squared=False)`, the `penalty` argument of `LogisticRegression` is deprecated in favor of `l1_ratio`, and `TargetEncoder`'s `random_state` and `shuffle` are deprecated since 1.9. The lessons use the current APIs.

## Skills Checklist

Identical to the list in [PROGRESS-TRACKER.md](../../PROGRESS-TRACKER.md#week-2-machine-learning-fundamentals). Tick a skill only when you can do it without help.

- [ ] Explain supervised vs unsupervised learning, and classification vs regression vs clustering
- [ ] Split data correctly and prevent data leakage with pipelines
- [ ] Train and tune linear and logistic regression, trees, random forests, gradient boosting, SVMs and K-Means
- [ ] Choose the right metric for a problem and interpret it
- [ ] Use cross-validation and diagnose overfitting and underfitting (bias and variance)
- [ ] Engineer and preprocess features with `ColumnTransformer`
- [ ] Explain model results to a non-specialist

## Resources

| Resource | Why |
|---|---|
| [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html) | The reference for every model and tool of the week; each lesson links to the relevant section |
| [scikit-learn: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html) | Leakage and inconsistent preprocessing, the themes of Lessons 2.6 and 2.7 |
| [An Introduction to Statistical Learning, with Applications in Python](https://www.statlearning.com/) | A free textbook that goes deeper into the theory of Chapters 5 to 7, at a gentle pace |
| [3Blue1Brown: Essence of linear algebra](https://www.3blue1brown.com/topics/linear-algebra) | Visual intuition for vectors and matrices (Chapter 4) |

## Before Moving On

You are ready for Week 3 when you can, without looking at the lessons:

- explain bias and variance with training and validation scores, and say what you would try in each case;
- build a pipeline with a `ColumnTransformer` and explain why every learned step must be inside it;
- review the columns of a new dataset and identify target leakage and identifiers;
- choose a metric for an imbalanced problem and a threshold from business costs;
- compare two models with cross-validation, fold by fold, and decide whether the difference is real;
- explain what permutation importance measures, and what it does not;
- explain why a random split can overestimate the performance of a model that will predict the future.

If one of these is shaky, spend an extra hour on the corresponding lesson and its exercises before starting Week 3, where these ideas meet neural networks.
