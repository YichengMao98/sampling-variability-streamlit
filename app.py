import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Sampling Variability Explorer", layout="wide")

st.title("Sampling Variability and 95% Confidence Intervals")
st.write(
    "Use this interactive tool to explore how sample means change across repeated random samples "
    "and how confidence intervals behave over repeated sampling."
)

@st.cache_data
def generate_population(dist_name, n_pop=20000):
    rng = np.random.default_rng(12345)

    if dist_name == "Normal":
        pop = rng.normal(loc=50, scale=10, size=n_pop)
    elif dist_name == "Right-skewed":
        pop = rng.gamma(shape=5, scale=10, size=n_pop)
    elif dist_name == "Uniform":
        pop = rng.uniform(low=20, high=80, size=n_pop)
    elif dist_name == "Bimodal":
        group = rng.binomial(1, 0.5, size=n_pop)
        pop = np.where(group == 0, rng.normal(40, 6, size=n_pop), rng.normal(60, 6, size=n_pop))
    else:
        pop = rng.normal(loc=50, scale=10, size=n_pop)

    return pop

def simulate_samples(pop, n, b, conf_level, seed):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(pop), size=(b, n))
    samples = pop[idx]

    means = samples.mean(axis=1)
    sds = samples.std(axis=1, ddof=1)

    z_map = {
        0.80: 1.2816,
        0.85: 1.4395,
        0.90: 1.6449,
        0.95: 1.9600,
        0.98: 2.3263,
        0.99: 2.5758,
    }
    z = z_map[conf_level]

    margins = z * sds / np.sqrt(n)
    lower = means - margins
    upper = means + margins
    true_mean = pop.mean()
    covers = (lower <= true_mean) & (upper >= true_mean)

    return pd.DataFrame(
        {
            "sample_id": np.arange(1, b + 1),
            "mean": means,
            "sd": sds,
            "lower": lower,
            "upper": upper,
            "covers": covers,
        }
    ), true_mean

with st.sidebar:
    st.header("Controls")
    dist_name = st.selectbox("Population distribution", ["Right-skewed", "Normal", "Uniform", "Bimodal"])
    n = st.slider("Sample size (n)", min_value=5, max_value=200, value=30, step=5)
    b = st.slider("Number of repeated samples", min_value=20, max_value=200, value=100, step=10)
    conf_level = st.select_slider(
        "Confidence level",
        options=[0.80, 0.85, 0.90, 0.95, 0.98, 0.99],
        value=0.95,
    )
    seed = st.number_input("Random seed", min_value=1, max_value=999999, value=123, step=1)
    st.markdown("---")
    st.markdown("### Guiding questions")
    st.markdown(
        """
- What happens to the spread of the sample means when `n` increases?
- Are all sample means identical across repeated samples?
- Does a 95% confidence interval mean there is a 95% chance the true mean is inside one fixed interval?
        """
    )

population = generate_population(dist_name)
results, true_mean = simulate_samples(population, n, b, conf_level, seed)

col1, col2, col3 = st.columns(3)
col1.metric("True population mean", f"{true_mean:.2f}")
col2.metric("Mean of sample means", f"{results['mean'].mean():.2f}")
col3.metric("Coverage rate", f"{100 * results['covers'].mean():.1f}%")

tab1, tab2, tab3 = st.tabs(["Population", "Sampling Distribution", "Confidence Intervals"])

with tab1:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(population, bins=40, edgecolor="white")
    ax.axvline(true_mean, linestyle="--", linewidth=2)
    ax.set_xlabel("Population values")
    ax.set_ylabel("Count")
    ax.set_title("Population distribution")
    st.pyplot(fig)

with tab2:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(results["mean"], bins=30, edgecolor="white")
    ax.axvline(true_mean, linestyle="--", linewidth=2)
    ax.set_xlabel("Sample mean")
    ax.set_ylabel("Count")
    ax.set_title("Sampling distribution of the sample mean")
    st.pyplot(fig)
    st.write("As the sample size increases, the sample means should vary less from one sample to another.")

with tab3:
    show_n = min(80, len(results))
    plot_df = results.iloc[:show_n].copy()
    fig, ax = plt.subplots(figsize=(8, 8))

    for i, row in enumerate(plot_df.itertuples(index=False)):
        color = "tab:green" if row.covers else "tab:red"
        ax.hlines(y=i, xmin=row.lower, xmax=row.upper, linewidth=1.5, color=color)
        ax.plot(row.mean, i, "o", color=color, markersize=4)

    ax.axvline(true_mean, linestyle="--", linewidth=2)
    ax.set_xlabel("Confidence interval")
    ax.set_ylabel("Sample index")
    ax.set_title(f"First {show_n} repeated {int(conf_level * 100)}% confidence intervals")
    st.pyplot(fig)
    st.write(
        "Green intervals contain the true population mean. Red intervals miss it. "
        "The confidence level refers to the long-run performance of the method across repeated samples."
    )

st.markdown("---")
st.subheader("Summary table")
summary_df = pd.DataFrame(
    {
        "Metric": [
            "Population distribution",
            "Sample size",
            "Number of repeated samples",
            "Confidence level",
            "True population mean",
            "Mean of sample means",
            "SD of sample means",
            "Coverage rate",
        ],
        "Value": [
            dist_name,
            n,
            b,
            conf_level,
            round(true_mean, 2),
            round(results["mean"].mean(), 2),
            round(results["mean"].std(ddof=1), 2),
            f"{100 * results['covers'].mean():.1f}%",
        ],
    }
)
st.dataframe(summary_df, use_container_width=True)

st.markdown("---")
st.subheader("Exit ticket prompt")
st.write(
    "In 1–2 sentences, explain why the sample mean changes across repeated random samples "
    "and what a 95% confidence interval means."
)
