"""
Construit les fichiers de données du projet à partir des sources.

Sources :
  - INSEE, Fichier des personnes décédées (data.gouv.fr, Licence Ouverte 2.0)
      https://www.data.gouv.fr/datasets/fichier-des-personnes-decedees
  - INSEE, Base du comparateur de territoires (millésime géographique 2026)
      https://www.insee.fr/fr/statistiques/2521169
  - API Découpage administratif (geo.api.gouv.fr) : coordonnées des communes, départements, régions

Usage :
    python scripts/build_dataset.py
"""

import json
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"          # téléchargements bruts (ignorés par git)
OUT = ROOT / "data"         # fichiers légers versionnés
RAW.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

URL_DECES = "https://static.data.gouv.fr/resources/fichier-des-personnes-decedees/20250210-094840/deces-2024.txt"
URL_OPPOSITION = "https://static.data.gouv.fr/resources/fichier-des-personnes-decedees/20261110-092257/fichier-opposition-deces-261110.csv"
URL_COMPARATEUR = "https://www.insee.fr/fr/statistiques/fichier/2521169/comparateur_csv.zip"
URL_GEO = "https://geo.api.gouv.fr"

SAMPLE_SIZE = 100_000
SEED = 42


def download(url: str, name: str) -> Path:
    path = RAW / name
    if not path.exists():
        print(f"Téléchargement de {url}")
        urllib.request.urlretrieve(url, path)
    return path


def geo_api(endpoint: str):
    with urllib.request.urlopen(f"{URL_GEO}/{endpoint}") as r:
        return json.load(r)


# ---------------------------------------------------------------------------
# 1. Fichier des personnes décédées 2024
# ---------------------------------------------------------------------------
def build_deces() -> pd.DataFrame:
    colspecs = [(0, 80), (80, 81), (81, 89), (89, 94), (94, 124),
                (124, 154), (154, 162), (162, 167), (167, 176)]
    names = ["nom_prenoms", "sexe", "date_naissance", "code_lieu_naissance",
             "commune_naissance", "pays_naissance", "date_deces",
             "code_lieu_deces", "num_acte"]
    df = pd.read_fwf(download(URL_DECES, "deces-2024.txt"), colspecs=colspecs,
                     names=names, dtype=str, encoding="utf-8", header=None)
    n0 = len(df)
    print(f"Fichier brut : {n0:,} enregistrements")

    # Respect du droit d'opposition
    opp = pd.read_csv(download(URL_OPPOSITION, "opposition.csv"), sep=";", dtype=str,
                      encoding="utf-8-sig")
    opp.columns = ["date_deces", "code_lieu_deces", "num_acte"]
    key = ["date_deces", "code_lieu_deces", "num_acte"]
    df["num_acte"] = df["num_acte"].str.strip()
    df = df.merge(opp.assign(_opp=1), on=key, how="left")
    df = df[df["_opp"].isna()].drop(columns="_opp")
    print(f"Après retrait des oppositions : {len(df):,}")

    # Dates : on écarte les dates partielles (jour/mois/année = 00) car l'âge exact serait inconnu
    bd = pd.to_datetime(df["date_naissance"], format="%Y%m%d", errors="coerce")
    dd = pd.to_datetime(df["date_deces"], format="%Y%m%d", errors="coerce")
    df["age_deces"] = ((dd - bd).dt.days / 365.25).round(2)
    df["date_deces"] = dd

    stats = {
        "date de naissance ou de décès incomplète": int((bd.isna() | dd.isna()).sum()),
        "décès survenu avant 2023 (enregistrement tardif)": int((dd.dt.year < 2023).sum()),
        "décès à l'étranger (code 99xxx)": int(df["code_lieu_deces"].str.startswith("99").sum()),
    }
    print("Lignes écartées (non exclusives) :", stats)

    mask = (bd.notna() & dd.notna() & (dd.dt.year >= 2023)
            & ~df["code_lieu_deces"].str.startswith("99")
            & df["age_deces"].between(0, 122))
    df = df[mask].copy()
    print(f"Après nettoyage : {len(df):,}")

    # Échantillon aléatoire
    df = df.sample(n=SAMPLE_SIZE, random_state=SEED).sort_values("date_deces")

    # Anonymisation : on ne conserve ni nom, ni prénom, ni date de naissance, ni numéro d'acte
    df["pays_naissance"] = df["pays_naissance"].fillna("FRANCE").str.strip()
    out = df[["sexe", "date_deces", "code_lieu_naissance", "pays_naissance",
              "code_lieu_deces", "age_deces"]].copy()
    out["date_deces"] = out["date_deces"].dt.strftime("%Y-%m-%d")
    out["sexe"] = out["sexe"].map({"1": "H", "2": "F"})
    return out.reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Caractéristiques des communes (comparateur de territoires INSEE)
# ---------------------------------------------------------------------------
MESURES = {  # (TAB_MEASURE, TIME_PERIOD) -> nom de colonne
    ("POP", "2023"): "pop_2023",
    ("POP", "2017"): "pop_2017",
    ("SUP", "2023"): "superficie_km2",
    ("POP_AGE_Y15T64", "2023"): "pop_15_64",
    ("DWELLINGS", "2023"): "logements",
    ("DWELLINGS_OCS_DW_MAIN", "2023"): "res_principales",
    ("DWELLINGS_OCS_DW_MAIN_TSH_100", "2023"): "res_princ_proprietaires",
    ("DWELLINGS_OCS_DW_SEC_DW_OCC", "2023"): "res_secondaires",
    ("DWELLINGS_OCS_DW_VAC", "2023"): "logements_vacants",
    ("DWELLINGS_POPSIZE", "2023"): "pop_menages",
    ("MED_SL", "2023"): "niveau_vie_median",
    ("PR_MD60", "2023"): "taux_pauvrete",
    ("DTH", "2022"): "deces_2022",
    ("DTH", "2023"): "deces_2023",
    ("LVB", "2022"): "naissances_2022",
    ("LVB", "2023"): "naissances_2023",
    ("UNIT_LOC", "2024"): "etablissements",
    ("UNIT_LOC_ACTIVITY_OQ", "2024"): "etab_admin_sante_social",
    ("UNIT_LOC_NUMBER_EMPL_E200T499", "2024"): "etab_200_499_sal",
    ("UNIT_LOC_NUMBER_EMPL_E_GE500", "2024"): "etab_500plus_sal",
    ("NBEMP_EMPFORM_2", "2023"): "emplois_salaries",
}


def build_communes() -> pd.DataFrame:
    with zipfile.ZipFile(download(URL_COMPARATEUR, "comparateur_csv.zip")) as z:
        with z.open("comparateur.csv") as f:
            comp = pd.read_csv(f, sep=";", dtype=str,
                               usecols=["GEO_OBJECT", "GEO", "TIME_PERIOD", "TAB_MEASURE", "OBS_VALUE"])
    comp = comp[comp["GEO_OBJECT"].isin(["COM", "ARM"])]
    comp["col"] = [MESURES.get((m, t)) for m, t in zip(comp["TAB_MEASURE"], comp["TIME_PERIOD"])]
    comp = comp.dropna(subset=["col"])
    comp["OBS_VALUE"] = pd.to_numeric(comp["OBS_VALUE"], errors="coerce")
    wide = comp.pivot_table(index="GEO", columns="col", values="OBS_VALUE", aggfunc="first")
    wide = wide.reindex(columns=list(MESURES.values()))
    wide.index.name = "code_commune"

    # Coordonnées + département (geo.api.gouv.fr)
    geo = geo_api("communes?type=commune-actuelle,arrondissement-municipal"
                  "&fields=code,centre,codeDepartement&format=json")
    g = pd.DataFrame({
        "code_commune": [c["code"] for c in geo],
        "dep": [c.get("codeDepartement") for c in geo],
        "lat": [c["centre"]["coordinates"][1] if c.get("centre") else np.nan for c in geo],
        "lon": [c["centre"]["coordinates"][0] if c.get("centre") else np.nan for c in geo],
    }).set_index("code_commune")
    communes = g.join(wide, how="outer")
    return communes.reset_index()


def build_coords() -> pd.DataFrame:
    """Coordonnées de toutes les communes, y compris déléguées/associées :
    les codes de naissance anciens correspondent souvent à des communes fusionnées depuis."""
    rows = []
    for t in ["commune-actuelle,arrondissement-municipal", "commune-deleguee,commune-associee"]:
        for c in geo_api(f"communes?type={t}&fields=code,centre&format=json"):
            if c.get("centre"):
                rows.append((c["code"], c["centre"]["coordinates"][1], c["centre"]["coordinates"][0]))
    return (pd.DataFrame(rows, columns=["code_commune", "lat", "lon"])
            .drop_duplicates("code_commune"))


def build_departements() -> pd.DataFrame:
    regions = {r["code"]: r["nom"] for r in geo_api("regions")}
    deps = pd.DataFrame(geo_api("departements?fields=code,nom,codeRegion"))
    deps = deps.rename(columns={"code": "dep", "nom": "nom_dep", "codeRegion": "code_region"})
    deps["nom_region"] = deps["code_region"].map(regions)
    return deps


if __name__ == "__main__":
    build_deces().to_csv(OUT / "deces_2024_echantillon.csv.gz", index=False)
    build_communes().to_csv(OUT / "communes.csv.gz", index=False)
    build_coords().to_csv(OUT / "coordonnees_communes.csv.gz", index=False)
    build_departements().to_csv(OUT / "departements.csv", index=False)
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:35s} {f.stat().st_size / 1e6:6.2f} Mo")
