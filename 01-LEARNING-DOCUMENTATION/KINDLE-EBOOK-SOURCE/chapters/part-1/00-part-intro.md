# Part I: AI and Machine Learning Foundations

Every AI system you will build in this book rests on a small number of ideas. Data is turned into numbers. A model with adjustable parameters makes predictions from those numbers. An algorithm measures how wrong the predictions are and adjusts the parameters to make them less wrong. Repeat that loop millions of times on enough data, and the model learns patterns that no one wrote down explicitly. Large language models are the most spectacular result of this loop, but they are not magic: they are the same loop, applied to text, at enormous scale.

Part I builds these foundations in the order you need them.

**Chapter 1** draws the map. It explains what artificial intelligence, machine learning, deep learning and foundation models are, how the field arrived where it is today, what makes AI software different from the software you already build, and what an AI engineer actually does.

**Chapters 2 and 3** cover the working environment of every AI engineer: professional Python, numerical computing with arrays, and data manipulation. These chapters are not a Python course. They focus on the concepts that matter specifically in AI work, such as why vectorized code is hundreds of times faster than loops, how data validation protects a system at its boundaries, and why data quality determines model quality.

**Chapter 4** explains the mathematics behind machine learning: vectors, matrices, derivatives, gradients and probability. Intuition comes first, formulas second, and only the parts you will actually use are included.

**Chapters 5, 6 and 7** cover classical machine learning: how models learn from examples, why they overfit, the main families of algorithms, and how to evaluate a model honestly. These ideas return later in the book, because evaluating an LLM application is the same problem with a new kind of model.

**Chapters 8 and 9** open the black box of neural networks. You will see how a network computes, how backpropagation finds the direction in which to adjust millions of parameters, and what it takes to train a deep network in practice.

**Chapters 10, 11 and 12** apply everything to language. They explain how text becomes tokens and vectors, how the attention mechanism lets every word look at every other word, how the transformer architecture is built, and how large language models are trained, adapted and used to generate text.

By the end of Part I, you will be able to explain, without hand-waving, what happens between the moment a prompt is sent to a language model and the moment the first word of the answer appears. Everything in the rest of the book builds on that understanding.
