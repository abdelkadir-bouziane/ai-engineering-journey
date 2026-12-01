# Chapter 3: Numerical Computing and Data Manipulation

Machine learning models do not see words, images or customers. They see numbers, arranged in arrays. Before any model can learn, data must be loaded, cleaned, transformed and turned into arrays of the right shape and type. After the model runs, its outputs must be analyzed and visualized. This work takes a large share of every AI project, and its quality determines the quality of everything that follows. A famous phrase in the field summarizes it: *garbage in, garbage out*.

This chapter explains the two libraries on which nearly all of this work is built. **NumPy** provides fast arrays of numbers and the operations on them; PyTorch tensors, which you will meet in Chapter 9, follow the same ideas. **pandas** provides tables with named columns of different types, the natural format for business data. You will learn how arrays are stored in memory and why that makes them fast, how to think in shapes and axes, how broadcasting works, how to transform tabular data with a small set of powerful operations, how to assess and improve data quality, and how to explore data visually. The chapter ends with tools for data that does not fit comfortably in memory.

## 3.1 Everything Becomes Numbers

Every kind of data used in AI is eventually represented as an array of numbers:

- A **table** of customers with 20 numerical attributes becomes a two-dimensional array with one row per customer and one column per attribute.
- A grayscale **image** of 28 by 28 pixels becomes a 28 by 28 array of brightness values. A color image adds a third dimension for the red, green and blue channels.
- A **text** is split into tokens, and each token becomes an integer identifier. Inside a language model, each token is then represented by a vector of hundreds or thousands of numbers (Chapter 10).
- A **batch** of 32 images, processed together for efficiency, becomes a four-dimensional array: images, channels, height and width.

The vocabulary for these arrays comes from mathematics. A single number is a **scalar**. A one-dimensional array is a **vector**. A two-dimensional array is a **matrix**. An array with any number of dimensions is often called a **tensor**, especially in deep learning. The number of dimensions is the array's **rank** or number of **axes**, and the size along each axis is its **shape**. A batch of 32 color images of 224 by 224 pixels has the shape (32, 3, 224, 224).

Thinking in shapes is the most important habit to build in this chapter. A large share of bugs in AI code are shape bugs: rows and columns swapped, a missing batch dimension, an operation applied along the wrong axis. Experienced practitioners constantly check and write down the shapes of their arrays.

## 3.2 The NumPy Array

### What an ndarray is

NumPy's central object is the **ndarray** (n-dimensional array). Unlike a Python list, which holds pointers to separate objects of any type, an ndarray holds raw numbers of a single type, called its **dtype**, in one contiguous block of memory. An array of one million 64-bit floating-point numbers occupies exactly eight million bytes, plus a small header.

Three pieces of information describe how the block of memory is interpreted: the **dtype** (how many bytes each element uses and how to read them), the **shape**, and the **strides**. Strides tell NumPy how many bytes to skip to move one step along each axis. For a 3 by 4 array of 8-byte integers stored row by row, moving one column means skipping 8 bytes, and moving one row means skipping 32 bytes (4 columns of 8 bytes). Strides are what make many operations, such as transposing or slicing, almost free: NumPy creates a new array header with different strides that points to the same memory, without copying any data.

### Data types

| dtype | Bytes | Typical use |
|---|---|---|
| `float64` | 8 | NumPy's default; scientific computing, classical ML |
| `float32` | 4 | Deep learning; half the memory of float64 |
| `float16`, `bfloat16` | 2 | Training and inference of large models on GPUs |
| `int64`, `int32` | 8, 4 | Counts, identifiers, token IDs |
| `bool` | 1 | Masks for filtering |

The choice of dtype is a trade-off between precision, memory and speed. Deep learning uses 32-bit and even 16-bit floating-point numbers, because neural networks tolerate small rounding errors and the savings are large: a model with seven billion parameters needs 28 GB of memory in float32 and 14 GB in a 16-bit format. Chapter 37 returns to this when discussing quantization. Memory arithmetic is worth practicing early: a table of one million rows and 100 float64 columns needs 800 MB, which is already a significant fraction of a laptop's memory.

### Views and copies

Because several arrays can share the same memory, NumPy distinguishes **views**, which share memory with another array, from **copies**, which own their data. Basic slicing, such as taking the first ten rows, returns a view: modifying the view modifies the original array. Indexing with a list of positions or a boolean mask returns a copy. This distinction is a classic source of bugs: code that modifies a slice to "prepare" data may silently change the original dataset. When you need an independent array, ask for one explicitly with `.copy()`.

## 3.3 Vectorization: Letting Native Code Do the Work

**Vectorization** means expressing a computation as operations on whole arrays instead of loops over elements. The operation is then executed by optimized native code, which processes elements in tight loops over contiguous memory and often uses special CPU instructions that handle several numbers at once.

The difference is not small. On the laptop used to prepare this book, computing the sum of the squares of ten million numbers took about half a second with a Python loop and about 4 milliseconds with a single NumPy call: more than 100 times faster. The gain depends on the operation, as the end of this section explains: expressions that create temporary arrays gain less, from a few times to a few tens of times.

```python
total = 0.0
for x in values:          # Python loop: one object per step
    total += x * x

total = np.dot(arr, arr)  # loop runs in native code
```

NumPy provides vectorized versions of almost everything. **Universal functions** (ufuncs) apply element by element: arithmetic operators, `np.exp`, `np.log`, `np.sqrt`, comparisons. **Aggregations** reduce an array to fewer values: `sum`, `mean`, `std`, `min`, `max`, `argmax`. Linear algebra functions handle products of vectors and matrices (Chapter 4).

Aggregations take an `axis` argument that says which dimension is collapsed. For a matrix with one row per customer and one column per attribute, `axis=0` collapses the rows and returns one value per column (for example the mean of each attribute), while `axis=1` collapses the columns and returns one value per row (for example the total per customer).

```text
          axis=1 (across columns) ->
        +-----+-----+-----+
 row 0  |  1  |  2  |  3  |  -> sum(axis=1): 6
 row 1  |  4  |  5  |  6  |  -> sum(axis=1): 15
        +-----+-----+-----+
 axis=0 ->  5     7     9     (sum(axis=0), down rows)
```

One subtle point matters for performance with large arrays. An expression such as `(a * b).sum()` first creates a temporary array for `a * b`, then sums it. For very large arrays, these temporary arrays cost memory and time, and specialized functions that combine the steps (such as `np.dot` here) are faster. In the measurement above, the version with a temporary array took about 22 milliseconds: about 20 times faster than the loop, but five times slower than `np.dot`. Element-by-element Python loops over a NumPy array are the worst case of all, because each element is first converted to a separate Python object.

## 3.4 Indexing, Slicing and Reshaping

NumPy offers several ways to select parts of an array, and the differences between them matter.

**Basic indexing and slicing** use integers and `start:stop:step` ranges, one per axis: `x[0]` is the first row, `x[:, 2]` is the third column, `x[10:20, :5]` is a block. Slices return views.

**Boolean masks** select elements that satisfy a condition. The expression `x > 0` produces an array of booleans with the same shape as `x`, and `x[x > 0]` returns the selected elements as a new one-dimensional array. Masks are the vectorized replacement for `if` statements inside loops.

**Fancy indexing** uses arrays of positions, as in `x[[0, 5, 9]]`. It returns a copy, and it is how you gather specific rows, for example to build a batch from shuffled indices.

**Reshaping** changes the shape without changing the data, as long as the total number of elements stays the same: a vector of 12 elements can be viewed as a 3 by 4 or a 2 by 6 matrix. **Transposing** swaps axes. **Adding an axis** of size one, written `x[:, np.newaxis]` or `x[:, None]`, turns a vector of shape (n,) into a column of shape (n, 1). Adding and removing axes of size one is constant in deep learning code, because many operations expect a batch dimension.

> **Warning:** a NumPy vector of shape (n,) is neither a row nor a column; it has only one axis. Combining it with a column of shape (n, 1) does not produce what most people expect, as the next section shows.

## 3.5 Broadcasting

Arithmetic between arrays of the same shape works element by element. **Broadcasting** is the set of rules that lets NumPy combine arrays of *different* shapes, by virtually stretching the smaller one without copying data.

The rules compare shapes from the last axis backwards. Two axes are compatible if they are equal or if one of them is 1. An axis of size 1 is stretched to match the other. If one array has fewer axes, it is treated as having extra axes of size 1 at the front.

```text
data      shape: (1000, 20)   1000 rows, 20 columns
means     shape:       (20,)  one mean per column
data - means  ->  (1000, 20)  means repeated on each row

col       shape: (5, 1)
row       shape:    (1, 4)
col + row ->         (5, 4)   every pair combined
```

The first example is the most common use: centering each column of a dataset by subtracting the column means, in one line and without a loop. The second example shows how broadcasting can produce every combination of two vectors, which is the basis of efficient pairwise computations, such as the distances between every query and every document in a similarity search (Chapter 16).

Broadcasting is powerful and, for the same reason, dangerous. If you subtract an array of shape (n,) from an array of shape (n, 1), you do not get n differences. You get an n by n matrix of every combination, with no error message. When n is a million, your program tries to allocate a matrix of a trillion elements. Checking shapes with assertions at important points is a cheap protection.

## 3.6 Random Numbers and Reproducibility

Randomness is everywhere in machine learning: splitting data into training and test sets, shuffling examples, initializing the parameters of a neural network, sampling from a language model. Computers produce **pseudo-random** numbers from a starting value called a **seed**. The same seed produces the same sequence of numbers, which makes experiments reproducible.

Modern NumPy code creates an explicit random **generator** with a seed, `rng = np.random.default_rng(42)`, and draws numbers from it (`rng.normal(...)`, `rng.integers(...)`, `rng.permutation(...)`). Passing a generator object around is cleaner than setting a global seed, because each component's randomness is explicit and independent. Older code uses `np.random.seed()` and global functions, which still work but are considered legacy.

Reproducibility has limits. Some GPU operations are not perfectly deterministic, different library versions may produce different random streams, and calls to hosted language models are not fully reproducible even with fixed settings. Fixing seeds is still essential: it makes most of your pipeline reproducible and lets you separate the effects of your changes from random noise.

## 3.7 Tabular Data with pandas

NumPy arrays hold a single data type. Real business data mixes types: a support ticket has an integer identifier, a creation date, a category, a priority, a free-text subject and a satisfaction score that may be missing. **pandas** provides the data structure for this kind of data.

A **DataFrame** is a table with named columns, each of which can have its own dtype. Each column is a **Series**, a one-dimensional array with labels. The labels of the rows form the **index**. Internally, a DataFrame is a collection of columns, each stored as an array. This **columnar** organization is why operations on whole columns are fast and operations that loop over rows are slow.

### Data types in pandas

pandas adds several useful types to NumPy's:

| dtype | Meaning |
|---|---|
| `int64`, `float64`, `bool` | Numbers and booleans, as in NumPy |
| `Int64`, `boolean` (capitalized) | Nullable versions that can hold missing values |
| `str` | Text (the default for text columns in pandas 3) |
| `category` | A column with a small set of repeated values, stored as integer codes |
| `datetime64` | Points in time, with vectorized date operations |

Choosing the right dtype matters. A column of country names stored as `category` uses a fraction of the memory of plain text and makes grouping faster. A date stored as text cannot be compared, sorted chronologically or grouped by month until it is converted.

**Missing values** have several representations: `NaN` (a special floating-point value meaning "not a number") for floats, `NaT` for dates, and `NA` for the nullable types. A classic surprise is that an integer column with a single missing value becomes a float column, because `NaN` is a float. The nullable `Int64` type avoids this.

### What changed in pandas 3

pandas 3, released in 2026, changed two behaviors that appear in almost every tutorial written before it. Both changes make code safer, but older examples may behave differently.

First, **copy-on-write** is now always enabled. Any DataFrame or Series derived from another one, such as a filtered subset or a selected column, behaves as an independent copy: modifying it never modifies the original. (Internally, pandas avoids actually copying the data until you modify it, which is where the name comes from.) A consequence is that **chained assignment**, such as `df["price"][df["price"] < 0] = 0`, no longer modifies `df` at all and produces a warning. The correct form is a single `loc` assignment: `df.loc[df["price"] < 0, "price"] = 0`.

Second, text columns now get a dedicated **string dtype**, displayed as `str`, instead of the generic `object` dtype that older code and outputs show. String operations are faster and missing text values are handled consistently.

### Selecting data

pandas provides two explicit selectors. `loc` selects by **labels**: `df.loc[rows, columns]`, where rows can be index labels or a boolean mask and columns are names. `iloc` selects by **integer positions**, like NumPy. Plain brackets, `df["column"]` or `df[mask]`, are convenient shortcuts for the most common cases. Using `loc` for any assignment avoids ambiguity.

## 3.8 Transforming Data: The Core Operations

A remarkably small set of operations covers most data manipulation. Learning them well is more valuable than memorizing the hundreds of methods pandas offers.

**Filtering** keeps the rows that satisfy a condition, expressed as a boolean mask: `df[df["priority"] == "high"]`. Conditions combine with `&` (and), `|` (or) and `~` (not), with parentheses around each condition.

**Creating and transforming columns** uses vectorized expressions on whole columns. pandas provides vectorized string methods under `.str` (lowercase, strip, contains, extract with regular expressions) and date methods under `.dt` (year, month, day of week, difference between dates). The method `assign` creates new columns and returns a new DataFrame, which allows **method chaining**: a sequence of transformations written as one readable pipeline.

A common anti-pattern is `apply` with a Python function over each row. It runs a Python function a million times for a million rows, which brings back the slowness of Python loops. Prefer vectorized column operations, and use `apply` only when no vectorized alternative exists.

**Grouping and aggregation** follows the pattern called **split-apply-combine**: split the rows into groups by the values of one or more columns, apply an aggregation to each group, and combine the results into a new table. "Average resolution time per category and priority" is one line: group by category and priority, then take the mean of the resolution time.

```text
 split by category     apply mean       combine
 billing:  4, 6   -->   billing: 5  --> category  mean
 technical: 10, 20 -->  technical: 15     billing     5
                                          technical  15
```

**Joining** combines two tables using a key, like SQL joins, with the method `merge`. An **inner** join keeps only keys present in both tables, a **left** join keeps every row of the left table and fills missing matches with missing values, and an **outer** join keeps everything. Joins have two classic pitfalls. If the key is not unique on both sides, the result has more rows than either input, because every matching pair produces a row; this silent multiplication of rows can inflate totals. And if keys have different types or formats on each side (an integer versus the same number stored as text), nothing matches. Checking row counts before and after every join is a good habit; pandas can also enforce the expected relationship with the `validate` argument.

**Reshaping** changes the layout of a table. In **long** format, each row is one observation (customer, month, value). In **wide** format, each row is an entity and each column a variable (customer, January, February, and so on). `pivot_table` goes from long to wide, and `melt` goes from wide to long. Most analysis and plotting tools work best with long data in which each variable is a column and each observation is a row, a convention called **tidy data**.

**Time series** operations treat dates specially: resampling to a coarser frequency (daily to weekly), rolling windows (average of the last seven days), and shifting values to compare each day with the previous one.

## 3.9 Data Quality and Preprocessing

Real data is messy. Values are missing, formats are inconsistent, the same category is spelled five ways, duplicates appear, and some values are simply impossible. **Data cleaning**, also called **preprocessing**, turns raw data into a dataset that can be trusted. It is not glamorous, but it routinely has more effect on the final quality of a model than the choice of algorithm.

### Dimensions of data quality

| Dimension | Question | Example of a problem |
|---|---|---|
| Completeness | Are values missing? | Satisfaction score empty for 30% of tickets |
| Validity | Do values respect the rules? | A rating of 7 on a 1 to 5 scale |
| Consistency | Is the same thing represented the same way? | "Email", "email", "E-mail" |
| Uniqueness | Are records duplicated? | The same ticket exported twice |
| Accuracy | Do values match reality? | A wrong country for a customer |
| Timeliness | Is the data recent enough? | Prices from last year |

### Missing values

Before deciding how to handle missing values, ask *why* they are missing. Statisticians distinguish three situations. Values can be **missing completely at random** (a sensor randomly failed), **missing at random** given other observed data (younger users skip the satisfaction survey more often), or **missing not at random**, where the missingness depends on the missing value itself (very unhappy customers do not answer the survey). In the last case, ignoring the missing rows biases every conclusion.

The main strategies are to **drop** rows or columns with missing values, which is safe only when few values are missing and they are missing at random; to **impute** them with a reasonable value, such as the median of the column or the most frequent category; to keep them as an explicit category ("unknown"), which is often the best choice for categorical data; and to add an **indicator column** recording that the value was missing, which lets a model learn from the missingness itself. Whatever you choose, record it.

### Outliers

An **outlier** is a value far from the others. Some outliers are errors (a resolution time of minus three hours, an age of 250), and some are real and important (a genuinely huge transaction, which might be fraud). Two simple detection rules are common. The **interquartile range (IQR) rule** flags values more than 1.5 times the interquartile range below the first quartile or above the third quartile. The **z-score rule** flags values more than about three standard deviations from the mean; it works best for roughly bell-shaped data and is itself distorted by extreme outliers. Detection only flags candidates: decide case by case whether to fix, remove, cap or keep them, based on what the values mean.

### Types, formats and consistency

Many quality problems are representation problems. Numbers arrive as text with currency symbols and thousand separators. Dates arrive in several formats in the same column. Booleans arrive as "t" and "f", "yes" and "no", or 1 and 0. Categories differ only in case or spacing. Placeholders such as "N/A", "unknown", "-" or "999" hide missing values inside apparently valid data. Cleaning means converting each column to its correct type, normalizing representations, and turning placeholders into real missing values.

### Duplicates

Exact duplicate rows are easy to find. **Near-duplicates**, the same entity with slight differences, are harder: decide which columns define the identity of a record (a ticket identifier, or a combination of customer and timestamp) and deduplicate on those, keeping the most recent or most complete version.

### Validation and documentation

Professional pipelines check data against explicit expectations: which columns must exist, their types, allowed ranges and categories, uniqueness of keys. These checks run every time new data arrives, because data that was clean last month may not be clean today. The same idea, validation at the boundary, was discussed for Pydantic in Chapter 2. Equally important, every cleaning decision should be documented, because each one changes the data that the model learns from, and someone will eventually ask why the numbers look the way they do.

> **Warning:** some preprocessing steps learn from the data, such as imputing with the median or scaling with the mean and standard deviation. When you later train a model, these values must be computed on the training data only, never on the test data. Otherwise, information from the test set leaks into training and makes the model look better than it is. Chapter 7 explains this **data leakage** in detail.

## 3.10 Exploratory Data Analysis and Visualization

**Exploratory data analysis (EDA)** is the process of getting to know a dataset before modeling it: its size, its columns and types, the distribution of each variable, relationships between variables, missing values, anomalies and surprises. EDA prevents expensive mistakes, such as training a model on a column that is mostly empty or on a target that leaks the answer.

### Summary statistics

A few statistics describe a numerical column. The **mean** is the average; the **median** is the middle value when the values are sorted. When a distribution is **skewed**, with a long tail of large values (incomes, prices, response times), the mean is pulled toward the tail and the median better describes a typical value. The **standard deviation** measures how spread out the values are. **Quantiles** split the sorted values into parts: the 25th percentile, median and 75th percentile are the **quartiles**, and the 95th or 99th percentile describes the tail. You will use percentiles constantly in Part IV, because latency is described by its percentiles, not its mean. For categorical columns, the counts of each category and the number of distinct values are the basic summaries.

### Choosing a chart

Every chart answers a question. Choose the chart from the question, not from what looks impressive.

| Question | Chart |
|---|---|
| How is one numerical variable distributed? | Histogram or box plot |
| How do categories compare? | Bar chart (sorted) |
| How do two numerical variables relate? | Scatter plot |
| How does a value evolve over time? | Line chart |
| How does a distribution differ between groups? | Box plots or violin plots side by side |
| How do many variables correlate? | Correlation heatmap |

### Principles of honest, readable charts

Label axes with units. Give the chart a title that states the question or the finding. Start bar chart axes at zero, because bar length encodes the value. Sort categories by value unless they have a natural order. Use color to encode meaning, not decoration, and remember that some readers are color-blind. Prefer several simple charts to one complex chart. Above all, look for the story: a chart in an analysis should lead to a conclusion that you can write in one sentence.

### Matplotlib and seaborn

**Matplotlib** is the foundational plotting library of Python. Its model has two main objects: a **figure**, the whole image, and one or more **axes**, the individual plots inside it. Professional code creates them explicitly (`fig, ax = plt.subplots()`) and calls methods on the axes, which makes multi-panel figures easy to build and avoids hidden global state. **seaborn** is built on Matplotlib and provides statistical charts, such as distributions and comparisons between groups, in one call from a DataFrame, with sensible defaults. In scripts and pipelines, charts are saved to files; in notebooks, they appear inline.

## 3.11 Beyond pandas: When Data Gets Larger

pandas loads the whole dataset into memory and usually needs several times the size of the data while transforming it. This is fine for most datasets in this book, but you should recognize the limits and the alternatives.

**File formats matter.** CSV is universal but slow to parse, untyped and large. **Parquet** is a columnar binary format that stores types, compresses well and lets you read only the columns you need. Converting a large CSV to Parquet once often makes every later step several times faster. Both pandas and the alternatives below use **Apache Arrow**, a standard in-memory columnar format, to exchange data efficiently.

**Process in chunks.** When data does not fit in memory, read and process it in pieces (pandas can read a CSV in chunks), aggregating as you go. Generators from Chapter 2 are the natural tool.

**Use a faster engine.** **Polars** is a DataFrame library written in Rust, with a different, expression-based API. It uses all CPU cores and can optimize a whole query before running it, which often makes it much faster than pandas on large data. **DuckDB** is an embedded analytical database that runs SQL directly on CSV and Parquet files, and on pandas DataFrames, very quickly. For an engineer who knows SQL well, DuckDB is often the fastest way to analyze a large file on a laptop.

When data grows beyond a single machine, distributed engines such as Apache Spark take over. That scale is outside the scope of this book, but the concepts of this chapter (columnar data, vectorized operations, grouping, joining and data quality) apply unchanged.

## Key Takeaways

- All data used in AI becomes arrays of numbers; think constantly in shapes and axes, because shape bugs are among the most common bugs in AI code.
- A NumPy array stores numbers of one dtype in contiguous memory; dtype choice trades precision for memory, which is why deep learning uses 32-bit and 16-bit floats.
- Slices are views that share memory with the original array; fancy and boolean indexing return copies. Use `.copy()` when you need independence.
- Vectorized operations run in native code and are typically 10 to more than 100 times faster than Python loops, depending on the operation; aggregations collapse the axis you specify.
- Broadcasting combines arrays of different shapes by stretching axes of size 1; it is powerful and can silently create huge arrays when shapes are wrong.
- Use explicit, seeded random generators to make experiments reproducible.
- pandas DataFrames are collections of typed columns; choose dtypes deliberately, prefer vectorized column operations to row-wise `apply`, and use `loc` for assignments. In pandas 3, derived objects behave as copies and text columns use the `str` dtype.
- Filtering, transforming, grouping, joining and reshaping cover most data manipulation; check row counts around joins.
- Data quality has several dimensions; understand why values are missing before handling them, investigate outliers rather than deleting them blindly, validate data at every ingestion, and document every cleaning decision.
- Explore data before modeling it, choose charts from questions, describe skewed data with medians and percentiles, and switch to Parquet, Polars or DuckDB when data outgrows pandas.
