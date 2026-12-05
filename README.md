<h1 align="center">
    <br>
        <img src="docs/banner.png" alt="The Talking Dead" width="260">
    <br>
    The Talking Dead
</h1>

<h4 align="center">Where do people die the oldest in France? Predicting age at death from 650,000 INSEE death records ⚰️</h4>

The Talking Dead is our **Machine Learning** course project at IMT Atlantique. We start from INSEE's [register of deceased persons](https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees) and add socio-economic indicators for each town. From there, we try to **predict the age at which a person dies** and to find out **which places and profiles go with the latest deaths**.

## ✨ Roadmap

- [x] **Team & topic**: pick the dataset (INSEE death records) and the question
- [ ] **Exploratory data analysis**: metadata, missing values, distributions, outliers, target study, correlations, maps
- [ ] **Unsupervised exploration**: PCA, K-Means clustering of towns, anomaly detection (Isolation Forest)
- [ ] **Data preparation**: town-level enrichment, feature engineering, scikit-learn pipelines, stratified train / val / test split
- [ ] **Baseline models**: Dummy, Ridge, Lasso, ElasticNet, polynomial Ridge, Random Forest and HistGradientBoosting, with 5-fold cross-validation and learning curves
- [ ] **Enhanced models**: nested cross-validation, hyperparameter tuning (parallel coordinates plots), advanced boosting and stacking
- [ ] **Extra task**: classification "death before 65"
- [ ] **What did not work**: separate notebook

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
