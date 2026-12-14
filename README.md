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
- [ ] **Enhanced models**: nested cross-validation, hyperparameter tuning (parallel coordinates plots), advanced boosting and stacking
- [ ] **Extra task**: classification "death before 65"
- [ ] **What did not work**: separate notebook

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
3. **Feature engineering**: 27 features. They include:
   - the place of origin: mainland France, overseas departments, French Algeria before 1962, or abroad;
   - mobility: same town or same department as the birthplace, and the distance between birth and death;
   - the season of death;
   - the share of people living outside ordinary households, which flags nursing homes;
   - the town's death and birth rates, its median income, and more.
4. **Split**: 60 / 20 / 20, stratified on age deciles. The test set is never used to choose a model or a setting: we score the baselines on it, then the final models.
5. **Pipelines**: a `ColumnTransformer` with median imputation plus a missing-value indicator, `StandardScaler` and `OneHotEncoder`. Each step is fitted on the training data only.
6. **Evaluation**: RMSE, MAE and R². We use 5-fold cross-validation with the same folds for every model, then score each model on the validation and test sets.

## 📊 Results

> These are the **baseline** results. They will be updated after hyperparameter tuning.

Baseline scores on the **test set**. RMSE and MAE are in years.

| Model | RMSE | MAE | R² |
| --- | --- | --- | --- |
| Dummy (mean) | 15.64 | 11.89 | 0.000 |
| Ridge | 14.80 | 11.01 | 0.106 |
| Lasso | 14.81 | 11.04 | 0.104 |
| ElasticNet | 14.82 | 11.05 | 0.103 |
| Polynomial Ridge (degree 2) | 14.64 | 10.88 | 0.124 |
| Random Forest | 14.51 | 10.74 | 0.140 |
| **HistGradientBoosting** | **14.39** | **10.70** | **0.154** |

- **Every model beats the dummy baseline, but not by much.** Age at death mostly depends on things the register does not record, such as health or cause of death.
- **Tree ensembles beat linear models.** The Random Forest overfits (training RMSE 13.2), while HistGradientBoosting gives the best trade-off.
- **Most important features**: sex comes first by far. Then come the birth-to-death distance, the town's death rate (a sign of hospitals and nursing homes), the country of birth and the share of people living outside ordinary households (nursing homes).
- **Where people die the oldest**: in rural areas and small towns of south-western and central France, especially towns with a nursing home. People die the youngest in large hospital cities and in young overseas departments (Mayotte, French Guiana).
- **A surprising result.** We expected people who die in their birth town to die older. They actually die younger: this group includes many babies who were born and died in the same hospital.

## 🧱 Blocking points

- **The raw file is too heavy for Colab and GitHub.** The 2024 file weighs 130 MB and uses a fixed-width text format. A script turns it once and for all into a compressed 100,000-row sample (1 MB), which the notebook reads straight from GitHub.
- **Only 6 usable columns.** The register is mostly made of place codes, with thousands of distinct values. We had to add INSEE's town-level data to get about twenty meaningful features.
- **Historical place codes.** About 9% of birth towns no longer exist. Some are former French departments in Algeria (`91352`, `92352`, `93352`), some belong to the Seine and Seine-et-Oise departments that existed before 1968, and some are Corsican codes from before 1976. We turned French Algeria into its own category. When a birthplace cannot be found, the distance is left missing and flagged with an indicator.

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
