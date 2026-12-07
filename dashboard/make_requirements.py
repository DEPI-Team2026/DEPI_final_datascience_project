"""
Write requirements.txt files from the packages installed in the Python you run this with.

Run it with the same Python that runs the notebooks and the app (the Anaconda one):

    C:/Users/ASUS/anaconda3/python.exe dashboard/make_requirements.py

It writes:
    dashboard/requirements.txt   packages the Streamlit app needs (used when deploying)
    requirements.txt             the app packages plus the ones the notebooks need

It also compares your versions with models/model_requirements.txt, because the saved model
must be loaded with the same scikit-learn version that trained it.
"""
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

APP = ["streamlit", "plotly", "pandas", "numpy", "pyarrow", "scikit-learn", "joblib"]
NOTEBOOKS = ["matplotlib", "seaborn", "scipy", "nltk", "tabulate"]


def version(pkg):
    try:
        return metadata.version(pkg)
    except metadata.PackageNotFoundError:
        return None


def lines(packages):
    out, missing = [], []
    for pkg in packages:
        v = version(pkg)
        (out if v else missing).append(f"{pkg}=={v}" if v else pkg)
    return out, missing


def main():
    app_lines, app_missing = lines(APP)
    nb_lines, nb_missing = lines(NOTEBOOKS)
    if app_missing or nb_missing:
        print("Not installed in this Python (install them, then run this again):", app_missing + nb_missing)

    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "requirements.txt").write_text("\n".join(app_lines) + "\n", encoding="utf-8")
    (ROOT / "requirements.txt").write_text("\n".join(app_lines + nb_lines) + "\n", encoding="utf-8")
    print("Wrote dashboard/requirements.txt and requirements.txt:")
    print("  " + "\n  ".join(app_lines + nb_lines))

    model_req = ROOT / "models" / "model_requirements.txt"
    if model_req.exists():
        trained = dict(l.strip().split("==") for l in model_req.read_text().splitlines() if "==" in l)
        for pkg in ("scikit-learn", "pandas", "numpy", "joblib"):
            if pkg in trained and version(pkg) != trained[pkg]:
                print(f"\nWARNING: the model was trained with {pkg} {trained[pkg]} but {version(pkg)} is installed here.")
    else:
        print("\n(models/model_requirements.txt not found, so the model versions were not compared.)")


if __name__ == "__main__":
    main()
