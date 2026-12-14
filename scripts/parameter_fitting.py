#!/usr/bin/env python3
"""Baseline parameter values from prior ranges (original notebook procedure).

Each microglial, cytokine, and damage parameter is given a prior range, taken
from the Vaughan et al. (2018) supplementary Cluster 1 ranges where reported and
otherwise set broadly. Values are drawn log-uniformly within each range, and the
median of the samples (in log space) is used as the baseline value.

The sampling is not seeded, so each run gives slightly different values. The
values used in the model are stored in src/glial_crosstalk/parameters.py.
"""

import os

import numpy as np
import pandas as pd

# Parameter Definitions
params = [
    # name, unit, lower, upper, notes
    ("k_n1", "1/h", 1e-2, 1e2, "Activation rate (prior; not in supplement)"),
    ("k_n12", "1/h", 1e-2, 1e2, "Activation rate (prior)"),
    ("x_n", "unitless", 1, 6, "Hill coefficient"),
    ("b_n", "pg/mL", 1e-3, 1e3, "Half-saturation constant"),
    ("a_inf1", "unitless", 0.1, 50, "Threshold factor"),
    ("k_n4", "1/h", 1e-2, 1e2, "Activation rate"),
    ("k_n10", "1/h", 1e-2, 1e2, "Activation rate"),
    ("z_n", "unitless", 1, 6, "Hill coefficient"),
    ("y_n", "pg/mL", 1e-3, 1e3, "Half-saturation constant"),
    ("s_mr", "cells/h", 1e-3, 1e3, "Resting microglia source"),
    ("mu_mr", "1/h", 1e-2, 10, "Decay rate"),
    ("tau_n4", "unitless", 0.1, 10, "Relative effectiveness"),
    ("tau_n10", "unitless", 0.1, 10, "Relative effectiveness"),
    ("g_n", "unitless", 1, 6, "Hill coefficient"),
    ("m_n", "pg/mL", 1e-3, 1e3, "Half-saturation"),
    ("k_M1base", "pg/mL/h", 1e-2, 1e2, "Baseline M1 cytokine release"),
    ("kcd", "unitless", 0.01, 100, "Damage effectiveness"),
    ("h_n", "unitless", 1, 6, "Hill coefficient (supplement ranges exist)"),
    ("v_n", "pg/mL", 1e-3, 1e3, "Half-saturation (supplement ranges exist)"),
    ("a_inf2", "unitless", 0.1, 50, "From supplement (Cluster ranges)"),
    ("k_pn1", "pg/mL/h", 0.07, 29.9, "From supplement Cluster 1 range"),
    ("mu_n1", "1/h", 1e-2, 10, "Decay rate (not in supplement)"),
    ("k_pn12", "pg/mL/h", 8.10, 49.88, "From supplement Cluster 1 range"),
    ("mu_n12", "1/h", 0.06, 0.63, "From supplement"),
    ("k_tbase", "pg/mL/h", 1e-2, 1e2, "Baseline Th2 release"),
    ("k_tn12", "unitless", 0.01, 100, "Relative IL12 effect"),
    ("c_n", "unitless", 1, 6, "Hill coefficient"),
    ("r_n", "pg/mL", 1e-3, 1e3, "Half-saturation"),
    ("k_M2base", "pg/mL/h", 1e-2, 1e2, "Baseline M2 cytokine release"),
    ("kc4", "unitless", 0.01, 100, "Effectiveness of IL4"),
    ("q_n", "unitless", 1, 6, "Hill coefficient"),
    ("w_n", "pg/mL", 1e-3, 1e3, "Half-saturation"),
    ("k_tn10", "pg/mL/h", 1e-2, 1e2, "IL10 from Th2"),
    ("k_pn10", "pg/mL/h", 1e-2, 1e2, "IL10 from M2"),
    ("mu_n10", "1/h", 0.30, 0.72, "From supplement Cluster 1"),
    ("k_tn4", "pg/mL/h", 1e-2, 1e2, "IL4 from Th2"),
    ("k_pn4", "pg/mL/h", 1e-2, 1e2, "IL4 from M2"),
    ("mu_n4", "1/h", 1e-2, 10, "Decay rate (not in supplement)"),
    ("alpha_n12", "1/h", 1e-2, 1e2, "Damage induction by IL12"),
    ("alpha_n1", "1/h", 1e-2, 1e2, "Damage induction by IL1"),
    ("r_M1", "damage units/h", 1e-3, 100, "Damage production by M1"),
    ("gamma_M1", "1/(h*unit)", 1e-3, 100, "Damage clearance by M1"),
    ("gamma_M2", "1/(h*unit)", 1e-3, 100, "Damage clearance by M2"),
]


def sample_params(priors):
    p = {}
    for k, (low, high) in priors.items():
        if low > 0:
            p[k] = 10 ** np.random.uniform(np.log10(low), np.log10(high))
        else:
            p[k] = np.random.uniform(low, high)
    return p


def get_median_params(priors, N=1000):
    sampled = []
    for i in range(N):
        sampled.append(sample_params(priors))
    # Median compute in log-space for positive params
    med = {}
    for k in priors:
        vals = np.array([s[k] for s in sampled])
        if np.all(vals > 0):
            med[k] = float(10 ** np.median(np.log10(vals)))
        else:
            med[k] = float(np.median(vals))
    return med


def main():
    df = pd.DataFrame(params, columns=["parameter", "unit", "lower_bound", "upper_bound", "notes"])

    # CSV in local directory
    os.makedirs("./data", exist_ok=True)
    path = "./data/model_parameter_priors.csv"
    df.to_csv(path, index=False)
    print(f"File saved to {os.path.abspath(path)}")

    df = pd.read_csv(path)
    priors = {r["parameter"]: (float(r["lower_bound"]), float(r["upper_bound"])) for _, r in df.iterrows()}

    median_params = get_median_params(priors, N=500)

    # General Value Output
    print("\nGeneral parameter set (median of sampled priors):")
    for k, v in median_params.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
