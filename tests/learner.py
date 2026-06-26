import pandas as pd
import random
from tests.chat_test import balence, simulate_once
from simwars.model.real_creatures import cre_dict
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from joblib import Parallel, delayed
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.multioutput import MultiOutputRegressor
from sklearn.inspection import permutation_importance


def estimate_unit_value(unit_a, unit_b, full_base, full_test):

    result = simulate_once(
        unit_a, unit_b,
        n_a=1000,
        n_b=1000,
        seed=0,
        full_base=full_base,
        full_test=full_test
    )

    damage_a = result["damage_a"]
    damage_b = result["damage_b"]

    r1 = result["units_a"]
    r2 = result["units_b"]

    # --- DAMAGE TERM ---
    dmg_total = damage_a + damage_b
    dmg_score = damage_b / (dmg_total + 1e-9)

    # --- SURVIVAL TERM ---
    surv_a = sum(max(0, u.health) for u in r1)
    surv_b = sum(max(0, u.health) for u in r2)

    tot_a = sum(max(0, u.max_health) for u in r1)
    tot_b = sum(max(0, u.max_health) for u in r2)

    return {
    "damage_a": damage_a/dmg_total,
    "survival_a": surv_a/tot_a,
    "damage_b": damage_b/dmg_total,
    "survival_b": surv_b/tot_b
}

def run_one_sample(seed):
    random.seed(seed)

    names = [
        c for c in cre_dict
        if cre_dict[c]["final"]
        and not cre_dict[c].get("ranged", False)
        and c != "Monster"
    ]

    unit_a, unit_b = random.choices(names, k=2)

    result = simulate_once(
        unit_a, unit_b,
        n_a=1000,
        n_b=1000,
        seed=seed,
        full_base=cre_dict,
        full_test=cre_dict,
        extended_return=True
    )

    rows = []

    for unit_name, is_a in [(unit_a, True), (unit_b, False)]:

        unit_stats = cre_dict[unit_name]
        opponent = unit_b if is_a else unit_a

        row = {}

        enemy_team = random.choices(names, k=6)

        opp_stats = extract_team_stats(enemy_team, cre_dict)


        # features
        for s in STATS:
            row[s] = unit_stats[s]
            row[f"opp_{s}"] = opp_stats[s]

        # targets (IMPORTANT PART)
        if is_a:
            row["damage"] = result["damage_a"]
            row["survival"] = result["survival_a"]
        else:
            row["damage"] = result["damage_b"]
            row["survival"] = result["survival_b"]

        row["unit_name"] = unit_name

        rows.append(row)

    return rows

def build_dataset_parallel(n_samples=1000, n_jobs=-1):
    seeds = list(range(n_samples))

    results = Parallel(n_jobs=n_jobs, backend="loky")(
        delayed(run_one_sample)(seed) for seed in seeds
    )

    # flatten results
    data = [row for batch in results for row in batch]

    return pd.DataFrame(data)

STATS = ["accuracy", "armor", "attacks", "power", "health"]

def extract_team_stats(team, cre_dict, exclude=None):
    stats = {s: 0 for s in STATS}

    for name in team:
        if name == exclude:
            continue

        unit = cre_dict[name]
        for s in STATS:
            stats[s] += unit[s]

    for s in STATS:
        stats[s] /= max(1, len(team)-1)

    return stats


def build_dataset(cre_dict, n_samples=3000):
    data = []
    names = list(cre_dict.keys())

    for _ in range(n_samples):

        team = random.choices(names, k=6)

        result = balence(
            team,
            full_test=cre_dict,
            save=False,
            no_print=True
        )


    

        # 🔥 IMPORTANT CHANGE HERE
        for unit_name, unit_value in result.items():

            team_stats = extract_team_stats(team, cre_dict, exclude=unit_name)

            unit_stats = cre_dict[unit_name]

            row = {}

            # team context (what it fought in)
            for s in STATS:
                row[f"team_{s}"] = team_stats[s]

            # individual unit stats
            for s in STATS:
                row[s] = unit_stats[s]

            # target
            row["value"] = unit_value
            row["unit_name"] = unit_name

            data.append(row)

    return pd.DataFrame(data)


df = build_dataset_parallel(n_samples=50000, n_jobs=-1)

features = STATS + [f"opp_{s}" for s in STATS]

X = df[features]
y = df[["damage", "survival"]]


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)


# model = make_pipeline(
#     PolynomialFeatures(degree=2, include_bias=False),
#     StandardScaler(),
#     LinearRegression()
# )


base_model = Ridge(alpha=1.0)

model = make_pipeline(
    StandardScaler(),
    MultiOutputRegressor(base_model)
)

model.fit(X_train, y_train)

print("R² score:", model.score(X_test, y_test))
multi = model.named_steps["multioutputregressor"]
models = multi.estimators_  # [damage_model, survival_model]

feature_names = X.columns


for i, name in enumerate(["damage", "survival"]):
    X_test_scaled = model.named_steps["standardscaler"].transform(X_test)

    r = permutation_importance(
        models[i],
        X_test_scaled,
        y_test.iloc[:, i],
        n_repeats=10,
        random_state=0,
    )

    print(f"\n=== {name.upper()} PERM IMPORTANCE ===")
    for feat, imp in zip(X.columns, r.importances_mean):
        print(f"{feat:15s} {imp:10.5f}")

def predict_unit_value(unit_stats, opponent_stats):
    row = {}

    for s in STATS:
        row[s] = unit_stats[s]

    for s in STATS:
        row[f"opp_{s}"] = opponent_stats[s]

    df = pd.DataFrame([row])
    return model.predict(df)[0]

test_unit = {
    "accuracy": 10,
    "armor": 8,
    "attacks": 2,
    "power": 12,
    "health": 14,
}
random_team = random.choices(list(cre_dict.keys()), k=6)
print(predict_unit_value(test_unit, extract_team_stats(random_team, cre_dict)))