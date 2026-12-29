<h1 align="center">
    <br>
        <img src="docs/banner.png" alt="The Talking Dead" width="260">
    <br>
    The Talking Dead
</h1>

<h4 align="center">Where do people die the oldest in France? Predicting age at death from 100,000 INSEE death records ⚰️</h4>

<p align="center">
  <a href="#-roadmap">Roadmap</a> •
  <a href="#%EF%B8%8F-getting-started">Getting started</a> •
  <a href="#-data">Data</a> •
  <a href="#-methodology">Methodology</a> •
  <a href="#-results">Results</a> •
  <a href="#-blocking-points">Blocking points</a> •
  <a href="#-ai-usage">AI usage</a> •
  <a href="#%EF%B8%8F-technologies">Technologies</a> •
  <a href="#-credits">Credits</a>
</p>

<p align="center">
  <a href="https://colab.research.google.com/github/matisbyar/the-talking-dead/blob/main/projet_the_talking_dead.ipynb">
    <img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/>
  </a>
</p>

The Talking Dead is our **Machine Learning** course project at IMT Atlantique. We start from INSEE's [register of deceased persons](https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees) and add socio-economic indicators for each town. From there, we try to **predict the age at which a person dies** and to find out **which places and profiles go with the latest deaths**.

## ✨ Roadmap

- [x] **Team & topic**: pick the dataset (INSEE death records) and the question
- [x] **Exploratory data analysis**: metadata, missing values, distributions, outliers, target study, correlations, maps
- [x] **Unsupervised exploration**: PCA, K-Means clustering of towns, anomaly detection (Isolation Forest)
- [x] **Data preparation**: town-level enrichment, feature engineering, scikit-learn pipelines, stratified train / val / test split
- [x] **Baseline models**: Dummy, Ridge, Lasso, ElasticNet, polynomial Ridge, Random Forest and HistGradientBoosting, with 5-fold cross-validation and learning curves
- [x] **Enhanced models**: nested cross-validation, hyperparameter tuning (parallel coordinates plots), stacking and voting
- [x] **New features**: INSEE indicators of the birth town, the only change that really lowered the error
- [x] **Final evaluation**: every model scored on the test set, with a paired bootstrap to check the differences
- [x] **What did not work**: separate notebook
- [x] **Extra task**: classification "death before 65", with the same nested cross-validation and a tuned decision threshold

## 🛠️ Getting started

### On Google Colab (recommended)

Click the **Open in Colab** badge above, then `Runtime > Run all`. The notebook reads the data straight from this repository: there is nothing to install or upload.

### Locally

You need [Git](https://git-scm.com) and [Python](https://www.python.org/downloads/) **3.10 or later**. From your terminal:

```bash
# Clone the project
$ git clone https://github.com/matisbyar/the-talking-dead.git

# Move into the project
$ cd the-talking-dead

# Install the dependencies
$ pip install pandas numpy scipy scikit-learn matplotlib seaborn jupyter

# Open the notebook
$ jupyter notebook projet_the_talking_dead.ipynb
```

The project has two notebooks:

| Notebook | Content |
| --- | --- |
| `projet_the_talking_dead.ipynb` | The main project: data, EDA, unsupervised exploration, models, tuning, stacking, birth-town features, final test evaluation and classification of deaths before 65 |
| `ce_qui_n_a_pas_marche.ipynb` | Everything we tried that did not help, with the numbers to prove it |

The tuning steps take about **3 hours** on a laptop the first time. Locally, their results are saved in `cache/` and reloaded on the next runs (set `RECALCULER = True` to compute them again).

### Rebuild the data (optional)

The files in `data/` are ready to use. To rebuild them from the official sources (about 150 MB downloaded into `raw/`):

```bash
$ python scripts/build_dataset.py
```

## 📦 Data

| File | Content | Source |
| --- | --- | --- |
| `data/deces_2024_echantillon.csv.gz` | 100,000 anonymized deaths registered in 2024: sex, date and town of death, town and country of birth, age at death | [INSEE, register of deceased persons](https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees) |
| `data/communes.csv.gz` | Population, housing, median income, births, deaths and businesses for ~35,000 towns and city districts | [INSEE, comparateur de territoires](https://www.insee.fr/fr/statistiques/2521169) |
| `data/coordonnees_communes.csv.gz` | Coordinates of every town, including merged former towns | [geo.api.gouv.fr](https://geo.api.gouv.fr) |
| `data/departements.csv` | Departments and regions | [geo.api.gouv.fr](https://geo.api.gouv.fr) |

People listed in INSEE's **opposition file** are removed. We keep **no last name, first name, birth date or death certificate number**.

## 🔬 Methodology

1. **Target**: `age_deces`, the exact age at death in years. The birth date is never used as a feature, because it would give the answer away.
2. **Enrichment**: each death is joined with the indicators of the town where it happened. Raw counts become rates and shares.
3. **Feature engineering**: 28 features. They include:
   - the place of origin: mainland France, overseas departments, French Algeria before 1962, or abroad;
   - mobility: same town or same department as the birthplace, and the distance between birth and death;
   - the season of death;
   - the share of people living outside ordinary households, which flags nursing homes;
   - the town's death and birth rates, its median income, and more.
4. **Split**: 60 / 20 / 20, stratified on age deciles. The test set is never used to choose a model or a setting: we score the baselines on it, then the final models.
5. **Pipelines**: a `ColumnTransformer` with median imputation plus a missing-value indicator, `StandardScaler` and `OneHotEncoder`. Each step is fitted on the training data only.
6. **Evaluation**: RMSE, MAE and R². We use 5-fold cross-validation with the same folds for every model, then score each model on the validation and test sets.
7. **Tuning**: `RandomizedSearchCV` inside a **nested cross-validation** (3 inner folds, 5 outer folds), so the reported score is not biased by the search. Parallel coordinates plots show which settings matter.
8. **Ensembles**: a `StackingRegressor` (ElasticNet, Random Forest and HistGradientBoosting, with a Ridge meta-model) and a `VotingRegressor` for comparison.
9. **Birth-town features**: the same 15 INSEE indicators, joined on the town of birth instead of the town of death. They mostly tell the model **when** the person was born: until the 1950s-60s, most people were born at home in their village, and today almost everyone is born in a town with a maternity hospital.
10. **Final check**: every model is scored on the test set, and a paired bootstrap (1,000 draws) gives a 95% confidence interval for the difference between two models.
11. **Classification**: we also predict whether the person died **before 65** (15% of deaths), with the same splits, folds and tuning. Models are compared on average precision, which focuses on the rare class, and the decision threshold is chosen on out-of-fold training predictions.

## 📊 Results

Final scores on the **test set**. RMSE and MAE are in years. No model, setting or feature was chosen by looking at these scores.

| Model | RMSE | MAE | R² |
| --- | --- | --- | --- |
| Dummy (mean) | 15.64 | 11.89 | 0.000 |
| ElasticNet (tuned) | 14.79 | 11.01 | 0.106 |
| Polynomial Ridge (tuned) | 14.64 | 10.88 | 0.125 |
| Random Forest (tuned) | 14.46 | 10.73 | 0.146 |
| HistGradientBoosting (tuned) | 14.39 | 10.67 | 0.154 |
| Stacking | 14.38 | 10.67 | 0.155 |
| **HistGradientBoosting + birth town (tuned)** | **13.67** | **10.19** | **0.237** |

- **One good feature beats all the tuning.** Tuning and stacking gained less than 0.01 year of RMSE. Adding the birth-town indicators gained 0.7 year and raised R² from 0.155 to 0.237. The paired bootstrap confirms it: the 95% interval of the gain is 0.64 to 0.79 year, and the model without the birth town never wins in 1,000 draws.
- **People born in a village die much older.** Those born in a town of fewer than 500 inhabitants die at 86.9 on average, against 74.0 for those born in a town of 50,000 to 100,000. The village does not make people live longer: it points to an older generation, born at home before maternity hospitals became the norm.
- **Where people die the oldest**: in the south-west and the centre of France (Nouvelle-Aquitaine, Centre-Val de Loire, Occitanie, Provence-Alpes-Côte d'Azur), especially in small rural towns with a nursing home. People die the youngest in large hospital cities and in young overseas departments (Mayotte, French Guiana). The final model finds this map back: its mean predicted age per region correlates at 0.90 with the real one.
- **Most important features**: sex comes first by far, followed by the density and population of the birth town, the country of birth and the death rate of the town of death (a sign of hospitals and nursing homes).
- **Age at death is still hard to predict.** Three quarters of the differences between people remain unexplained: the register says nothing about health or cause of death. Young deaths are predicted very badly (more than 50 years of error before age 30), as the model keeps its predictions close to the average.
- **A surprising result.** We expected people who die in their birth town to die older. They actually die younger: this group includes many babies who were born and died in the same hospital.
- **What did not work** (see `ce_qui_n_a_pas_marche.ipynb`): fixing the polynomial Ridge, target encoding and K-Means clusters of the town of death, `QuantileTransformer`, clipping, `KNNImputer`, an absolute-error loss, a transformed target and oversampling the deaths before 65. None of them beat the tuned HistGradientBoosting by more than 0.02 year.

### Death before 65

Scores on the **test set** for the classification task. AP is the average precision (area under the precision-recall curve).

| Model | AP | AUC |
| --- | --- | --- |
| Dummy (class share) | 0.148 | 0.500 |
| Logistic regression (tuned) | 0.317 | 0.757 |
| Random Forest (tuned) | 0.371 | 0.778 |
| Stacking | 0.389 | 0.786 |
| **HistGradientBoosting (tuned)** | **0.395** | **0.786** |

- **It finds 61% of the deaths before 65**, with a threshold of 0.21, but only one alert out of three is right.
- **Changing the question does not add information.** Ranking people by the age our regression model predicts works just as well: the 95% interval of the AP difference is -0.008 to 0.006.

## 🧱 Blocking points

- **The raw file is too heavy for Colab and GitHub.** The 2024 file weighs 130 MB and uses a fixed-width text format. A script turns it once and for all into a compressed 100,000-row sample (1 MB), which the notebook reads straight from GitHub.
- **Only 6 usable columns.** The register is mostly made of place codes, with thousands of distinct values. We had to add INSEE's town-level data to get about twenty meaningful features.
- **Historical place codes.** About 9% of birth towns no longer exist. Some are former French departments in Algeria (`91352`, `92352`, `93352`), some belong to the Seine and Seine-et-Oise departments that existed before 1968, and some are Corsican codes from before 1976. We turned French Algeria into its own category. When a birthplace cannot be found, the distance is left missing and flagged with an indicator.
- **A model that predicted 31,163 years.** The polynomial Ridge looked fine on average, but it predicted absurd ages for two deaths in Mayotte and Saint-Barthélemy, two towns with no INSEE population data. The degree-2 terms multiplied their missing-value indicators and far-away coordinates together. Keeping the indicators out of the polynomial terms, or clipping the predictions, removes the absurd ages, but the model still stays behind the tree ensembles.
- **Long computations.** Nested cross-validation and stacking take about 3 hours. We cache their results with `joblib`, so the notebook can be run again in a few minutes.

## 🤖 AI usage

We used the AI Assistant Claude to help us bring down the file size of the datasets, give us some useful functions and algorithms and to help us fix the problems we were facing with data visualization.

## 🕹️ Technologies

<img src="https://skillicons.dev/icons?i=python,sklearn,github" alt="Technologies used" />

#### Plus
  - [pandas](https://pandas.pydata.org) and [NumPy](https://numpy.org) for data handling
  - [scikit-learn](https://scikit-learn.org) for pipelines, models, cross-validation, PCA, K-Means and Isolation Forest
  - [Matplotlib](https://matplotlib.org) and [seaborn](https://seaborn.pydata.org) for the charts
  - [Google Colab](https://colab.research.google.com) to run and share the notebook

## 🤠 Credits

<table>
    <tr>
        <td align="center">
            <a href="https://github.com/HeineZo">
                <img src="https://avatars.githubusercontent.com/u/85509892?v=4" width="100px;" alt="Profile picture" style="border-radius: 100%"/>
                <br />
                <sub><b>Enzo</b></sub>
            </a>
            <br />
        </td>
        <td align="center">
            <a href="https://github.com/matisbyar">
                <img src="https://github.com/matisbyar.png" width="100px;" alt="Profile picture" style="border-radius: 100%"/>
                <br />
                <sub><b>matisbyar</b></sub>
            </a>
            <br />
        </td>
    </tr>
</table>

Data from [INSEE](https://www.insee.fr) (register of deceased persons and comparateur de territoires, Licence Ouverte 2.0) and [geo.api.gouv.fr](https://geo.api.gouv.fr).
