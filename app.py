import numpy as np
import plotly.graph_objects as go
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Linear Model Coefficient Challenge", page_icon="🎯", layout="wide"
)


# Initialize session state
if "level" not in st.session_state:
    st.session_state.level = 1
    st.session_state.num_coefficients = 1
    st.session_state.num_data_points = 20
    st.session_state.r2_threshold = 0.95
    st.session_state.true_coefficients = []
    st.session_state.data_X = []
    st.session_state.data_y = []
    st.session_state.init_level = True


def generate_coefficients(num_coefficients):
    """Generate random coefficients from normal distribution"""
    coefficients = []
    for _ in range(num_coefficients):
        coef = np.random.normal(0, 1)
        # Clamp coefficient to input range
        coef = np.clip(coef, -5.0, 5.0)
        coefficients.append(coef)

    # Clamp intercept to input range
    intercept = np.random.uniform(-2, 2)
    intercept = np.clip(intercept, -3.0, 3.0)
    coefficients.append(intercept)
    return coefficients


def generate_data(true_coefficients, num_data_points):
    """Generate synthetic data points"""
    num_features = len(true_coefficients) - 1
    X = []
    y = []

    for _ in range(num_data_points):
        x = [(np.random.random() - 0.5) * 4 for _ in range(num_features)]

        # Calculate true y value
        y_val = sum(x[j] * true_coefficients[j] for j in range(num_features))
        y_val += true_coefficients[-1]  # intercept
        X.append(x)
        y.append(y_val)

    X, y = np.array(X), np.array(y)

    # Sort by y values for cleaner visualization
    sort_indices = np.argsort(y)
    return X[sort_indices], y[sort_indices]


def calculate_r2(y_true, y_pred):
    """Calculate R², which can be arbitrarily negative for poor predictions."""
    mean_y = np.mean(y_true)
    ss_tot = np.sum((y_true - mean_y) ** 2)
    ss_res = np.sum((y_true - y_pred) ** 2)
    return 1 - (ss_res / ss_tot) if ss_tot != 0 else 0


def format_r2(score, threshold):
    """Show extra precision when rounding would make a miss look like a win."""
    for precision in (3, 6):
        label = f"{score:.{precision}f}"
        if (float(label) >= threshold) == (score >= threshold):
            return label
    return str(float(score))


def make_predictions(X, coefficients):
    """Make predictions using given coefficients"""
    return X @ coefficients[:-1] + coefficients[-1]


def format_equation(coefficients, *, compact=False):
    subscripts = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    terms = []
    for i, value in enumerate(coefficients[:-1], start=1):
        index = str(i).translate(subscripts) if compact else f"_{i}"
        sign = "+" if i > 1 and value >= 0 else ""
        terms.append(f"{sign}{value:.3f}x{index}")
    return "y = " + "".join(terms) + f"{coefficients[-1]:+.3f}"


def create_plot(y_true, y_pred):
    """Create interactive plot using Plotly"""
    x_values = np.arange(len(y_true))

    # Create figure
    fig = go.Figure()

    # Add true data points
    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=y_true,
            mode="markers",
            name="True Data",
            marker={
                "size": 10,
                "color": "rgba(86, 171, 47, 0.8)",
                "line": {"width": 1, "color": "white"},
            },
        )
    )

    # Add predicted points
    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=y_pred,
            mode="markers",
            name="Predictions",
            marker={
                "size": 8,
                "color": "rgba(102, 126, 234, 0.6)",
                "line": {"width": 1, "color": "white"},
            },
        )
    )

    # Add error lines as single multi-line trace
    error_x = []
    error_y = []
    for i in range(len(x_values)):
        error_x.extend([x_values[i], x_values[i], None])
        error_y.extend([y_true[i], y_pred[i], None])

    fig.add_trace(
        go.Scatter(
            x=error_x,
            y=error_y,
            mode="lines",
            name="Error Lines",
            line={"color": "rgba(255, 0, 0, 0.3)", "width": 2},
            showlegend=False,
        )
    )

    # Update layout
    fig.update_layout(
        title="Model Fitting Visualization",
        xaxis_title="Data Point Index",
        yaxis_title="Y",
        height=500,
        showlegend=True,
        hovermode="closest",
        template="plotly_white",
        legend={"yanchor": "top", "y": 0.99, "xanchor": "right", "x": 0.99},
    )

    return fig


# Initialize level if needed
if st.session_state.init_level:
    st.session_state.true_coefficients = generate_coefficients(
        st.session_state.num_coefficients
    )
    st.session_state.data_X, st.session_state.data_y = generate_data(
        st.session_state.true_coefficients,
        st.session_state.num_data_points,
    )

    st.session_state.init_level = False

# Use the same input widgets at every width, including after device rotation.
st.html("""
<style>
.st-key-scores {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
}
@media (min-width: 641px) {
    div:has(> .st-key-mobile), div:has(> .st-key-help) { display: none; }
    .st-key-game {
        display: grid;
        grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
        align-items: start;
    }
    .st-key-game > :last-child { order: -1; }
}
@media (max-width: 640px) {
    [data-testid="stHeader"], div:has(> .st-key-desktop),
    div:has(> .st-key-instructions), .st-key-game > :last-child { display: none; }
    [data-testid="stMainBlockContainer"] { padding-block: 0.75rem 2rem; }
    [data-testid="stMainBlockContainer"] .stVerticalBlock { gap: 0.4rem; }
    .fit-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.25rem;
        font-size: 0.875rem;
    }
    .fit-row strong { font-size: clamp(1rem, 5vw, 1.25rem); }
    .fit-score { padding-block: 4px 8px; border-bottom: 1px solid #8885; }
    .fit-score strong { font-variant-numeric: tabular-nums; }
    .fit-key { justify-content: center; gap: 1rem; font-size: 0.8rem; margin-top: 6px; }
    .fit-equation { font: 0.85rem/1.5 monospace; text-align: center; overflow-wrap: anywhere; }
    .st-key-game .stNumberInput {
        display: grid;
        grid-template-columns: minmax(0, 1fr) max(10.5rem, 53%);
        align-items: center;
        gap: 4px;
    }
    .st-key-game .stNumberInput label { margin: 0; padding: 0; }
    .st-key-game [data-testid="stNumberInputContainer"] {
        height: 46px;
        display: grid;
        grid-template-columns: 44px minmax(0, 1fr) 44px;
    }
    .st-key-game [data-testid="stNumberInputContainer"] > div:has(button) { display: contents; }
    .st-key-game [data-testid="stNumberInputStepDown"] { order: -1; }
    .st-key-game input {
        height: 44px;
        text-align: center;
        padding: 0;
        font-size: max(1rem, 16px);
    }
    .st-key-game .stNumberInput button { width: 44px; height: 44px; }
    .st-key-help summary { min-height: 44px; }
}
@media (max-width: 640px) and (max-height: 590px) {
    [data-testid="stMainBlockContainer"] { padding-top: 6px; }
    [data-testid="stMainBlockContainer"] .stVerticalBlock { gap: 2px; }
    .fit-score { padding-block: 1px 3px; }
}
</style>
""")

threshold = st.session_state.r2_threshold
with st.container(key="desktop"):
    st.title("🎯 Linear Model Coefficient Challenge")
    with st.container(key="scores"):
        st.metric("Level", st.session_state.level)
        score_display = st.empty()
    st.info(f"Use **−** or **+** to reach **R² ≥ {threshold}**.")
    equation_display = st.empty()

with st.container(key="mobile"):
    mobile_header = st.empty()
    mobile_plot = st.empty()
    mobile_equation = st.empty()

with st.container(key="game"):
    controls = st.container()
    plot = st.empty()

with controls:
    # Each level gets fresh widget keys, so its inputs start at zero.
    coefficients = []
    for i in range(st.session_state.num_coefficients):
        value = st.number_input(
            f"Coefficient a_{i + 1} (x_{i + 1})",
            min_value=-5.0,
            max_value=5.0,
            value=0.0,
            step=0.1,
            format="%.3f",
            key=f"coef_{i}_{st.session_state.level}",
        )
        coefficients.append(value)

    # Intercept number input
    intercept = st.number_input(
        "Intercept b",
        min_value=-3.0,
        max_value=3.0,
        value=0.0,
        step=0.1,
        format="%.3f",
        key=f"intercept_{st.session_state.level}",
    )
    coefficients.append(intercept)

# Score and plot the same predictions from the current inputs.
y_pred = make_predictions(st.session_state.data_X, coefficients)
st.session_state.current_r2 = calculate_r2(st.session_state.data_y, y_pred)
score = format_r2(st.session_state.current_r2, threshold)
score_display.metric("R² Score", score)

equation_display.markdown(f"**Model** `{format_equation(coefficients)}`")

fig = create_plot(st.session_state.data_y, y_pred)
plot.plotly_chart(fig, width="stretch")

mobile_header.html(f"""
<div class="fit-row">
    <strong role="heading" aria-level="1">🎯 Coefficient Challenge</strong>
    <b>Level {st.session_state.level}</b>
</div>
<div class="fit-row fit-score">
    <strong aria-live="polite">R² {score}</strong><span>Goal ≥ {threshold}</span>
</div>
<div class="fit-row fit-key">
    <span><b style="color:#56ab2f">●</b> Target</span>
    <span><b style="color:#667eea">■</b> Prediction</span>
    <span><b style="color:#df6565">│</b> Error</span>
</div>
""")
# Reuse the same traces with compact axes and leave vertical swipes to the page.
fig.update_layout(
    height=224,
    title_text=None,
    xaxis_title_text=None,
    yaxis_title_text=None,
    margin={"l": 4, "r": 8, "t": 6, "b": 4},
    showlegend=False,
)
fig.update_traces(marker_symbol="square", selector={"name": "Predictions"})
mobile_plot.plotly_chart(
    fig,
    width="stretch",
    config={"staticPlot": True, "displayModeBar": False},
)
compact_equation = format_equation(coefficients, compact=True)
mobile_equation.html(f'<div class="fit-equation">{compact_equation}</div>')


def level_complete():
    return st.session_state.current_r2 >= st.session_state.r2_threshold


# Show success dialog if applicable
@st.dialog("🎉 Level Complete!")
def success_dialog():
    # Dialog interactions rerun independently of the rest of the app.
    if not level_complete():
        st.rerun()

    st.write(f"**Excellent! You've achieved R² ≥ {threshold}!**")
    st.write(
        f"You successfully found the coefficients for level {st.session_state.level}."
    )

    if st.button("Next Level →", type="primary"):
        st.session_state.level += 1
        st.session_state.num_coefficients += 1
        st.session_state.init_level = True
        st.rerun()


if level_complete():
    st.balloons()  # Celebration effect
    success_dialog()


# Footer with instructions
with st.container(key="help"), st.expander("How to play"):
    st.markdown(
        "Tap **−** or **+**, or type a value. Bring the blue squares closer "
        "to the green dots to shorten the red error lines. "
        f"Reach **R² ≥ {threshold}** to add another coefficient."
    )

with st.container(key="instructions"):
    st.markdown("---")
    st.markdown(f"""
### 📖 How to Play:
1. **Adjust the number inputs** to change the coefficient values
2. **Watch the plot update** in real-time as you modify the coefficients
3. **Green dots** represent the true data points
4. **Blue dots** show your model's predictions
5. **Red lines** indicate the error between true and predicted values
6. **Achieve R² ≥ {threshold}** to progress to the next level with more coefficients!

This challenge demonstrates why manual coefficient tuning becomes increasingly difficult as the number of parameters grows,
highlighting the importance of optimization algorithms like gradient descent in machine learning.
""")
