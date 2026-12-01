# Term Deposit Campaigns: Can a Model Choose Whom to Call?

*For the marketing team. Data: 41,176 phone contacts from May 2008 to November 2010 (UCI Bank Marketing, Moro et al., 2014), after removing 12 duplicate rows. 11.3% of the contacts ended in a subscription.*

## What we did

We trained models that score a client **before** the call, using what the bank knows at that moment: client data (age, job, loans...), past campaign contacts, the month and day, and five national economic indicators. The call duration was excluded: it is only known after the call, and with it the model looks almost perfect (ROC AUC 0.93) but would be useless in practice. We compared a logistic regression and a gradient boosting model on 80% of the contacts and kept 20% aside for a single final test.

## Results

Gradient boosting was slightly but consistently better (it won in 4 of 5 validation folds). On the 8,236 test contacts:

| If we call... | Subscription rate |
|---|---|
| Clients at random | 11.3% |
| The 10% best-scored clients | **52.5%** (4.7 times more) |

## What this number really measures

Before using the model, we checked what drives this result. Three findings change the picture:

1. **Most of the score comes from timing, not from the clients.** The subscription rate changed enormously over time: 4.8% of the contacts succeeded in 2008, 19.5% in 2009 and 52.1% in 2010, while the number of calls fell from 27,682 to 2,058. A model that knows **only** the month and the economic indicators, and nothing about the client, scores almost as well as the full model (ROC AUC 0.807 against 0.813).
2. **Within one campaign month, the model helps much less.** When we compare clients called in the same month, which is your actual decision, the best 10% subscribe 1.8 times more often than average, not 4.7 times. The ranking quality inside a month is modest (ROC AUC 0.58, where 0.5 is random).
3. **The model does not transfer well to later periods.** Trained on May 2008 to May 2009 and tested on the following months, the gradient boosting model's ROC AUC falls to 0.58, and it predicts a 6.5% subscription rate when the real rate was 30.8%. The economic situation of the later months was new: 99% of their euribor rates were lower than any rate seen in training. A simpler logistic regression degraded less (ROC AUC 0.75), because it extends trends instead of stopping at the edge of what it has seen, but its probabilities were also too low.

## Answers to your two questions

1. **How many of the top 10% will subscribe?** On a list that mixes periods, about half. On the list of a single campaign, expect about **twice** the average rate of that campaign, not five times.
2. **Can we trust the model for the next campaigns?** Not as it is. Its probabilities are tied to the economic period it was trained on, and they were badly wrong when the period changed.

## Recommendation

- **Do not deploy the model to rank clients yet.** A modest gain (about 2 times the average rate) is still worth testing, but only with a controlled pilot: in the next campaign, call half of a list in model order and half at random, and compare the results.
- **Collect better client information.** With the current client data alone, ranking within a campaign is weak (ROC AUC about 0.55). Account balances, product holdings and the history of past contacts would likely matter more than the variables we have.
- **Evaluate and retrain on recent data.** Any future model must be tested on the most recent months, not on a random sample, retrained regularly, and monitored for changes in the economic context.
- **Be careful with the timing effect.** Success rates rose when the bank made far fewer calls. This may reflect better targeting by the agents, a different offer or different economic conditions; the data cannot tell which, so the timing effect is not a reason to change the campaign calendar on its own.
