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
    st.session_state.user_coefficients = []
    st.session_state.data_X = []
    st.session_state.data_y = []
    st.session_state.show_success = False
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
    """Calculate R² score"""
    mean_y = np.mean(y_true)
    ss_tot = np.sum((y_true - mean_y) ** 2)
    ss_res = np.sum((y_true - y_pred) ** 2)
    r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
    return max(-1, r2)  # R² can be negative for very bad fits


def make_predictions(X, coefficients):
    """Make predictions using given coefficients"""
    return X @ coefficients[:-1] + coefficients[-1]


def create_plot(X, y_true, user_coefficients):
    """Create interactive plot using Plotly"""
    y_pred = make_predictions(X, user_coefficients)
    x_values = np.arange(len(X))

    # Create figure
    fig = go.Figure()

    # Add true data points
    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=y_true,
            mode="markers",
            name="True Data",
            marker=dict(
                size=10,
                color="rgba(86, 171, 47, 0.8)",
                line=dict(width=1, color="white"),
            ),
        )
    )

    # Add predicted points
    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=y_pred,
            mode="markers",
            name="Predictions",
            marker=dict(
                size=8,
                color="rgba(102, 126, 234, 0.6)",
                line=dict(width=1, color="white"),
            ),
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
            line=dict(color="rgba(255, 0, 0, 0.3)", width=2),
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
        legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99),
    )

    return fig


# Initialize level if needed
if st.session_state.init_level:
    st.session_state.true_coefficients = generate_coefficients(
        st.session_state.num_coefficients
    )
    st.session_state.user_coefficients = [
        0.0 for _ in range(st.session_state.num_coefficients + 1)
    ]
    st.session_state.data_X, st.session_state.data_y = generate_data(
        st.session_state.true_coefficients,
        st.session_state.num_data_points,
    )

    # Calculate initial R² with random coefficients
    y_pred = make_predictions(
        st.session_state.data_X, st.session_state.user_coefficients
    )
    st.session_state.current_r2 = calculate_r2(st.session_state.data_y, y_pred)

    st.session_state.init_level = False
    st.session_state.show_success = False

# Main UI
st.title("🎯 Linear Model Coefficient Challenge")
st.markdown("### Can you manually find the right coefficients?")

# Metrics row
col1, col2 = st.columns(2)

with col1:
    st.metric("Level", st.session_state.level)

# Calculate R² for display (will be recalculated if coefficients change)
if hasattr(st.session_state, "current_r2"):
    current_r2 = st.session_state.current_r2
else:
    y_pred = make_predictions(
        st.session_state.data_X, st.session_state.user_coefficients
    )
    current_r2 = calculate_r2(st.session_state.data_y, y_pred)
    st.session_state.current_r2 = current_r2

with col2:
    st.metric("R² Score", f"{current_r2:.3f}")

st.info("🎯 **Goal:** Achieve R² ≥ 0.95 to advance to the next level")

# Display equation
equation_parts = []
for i in range(st.session_state.num_coefficients):
    coef_val = st.session_state.user_coefficients[i]
    sign = "+" if i > 0 and coef_val >= 0 else ""
    equation_parts.append(f"{sign}{coef_val:.2f}x_{i + 1}")
intercept = st.session_state.user_coefficients[-1]
sign = "+" if intercept >= 0 else ""
equation_parts.append(f"{sign}{intercept:.2f}")

equation = "y = " + "".join(equation_parts)
st.markdown(f"### Model: `{equation}`")

# Create two columns for plot and controls
plot_col, control_col = st.columns([2, 1])

with plot_col:
    fig = create_plot(
        st.session_state.data_X,
        st.session_state.data_y,
        st.session_state.user_coefficients,
    )
    st.plotly_chart(fig, use_container_width=True)

with control_col:
    st.markdown("### Adjust Coefficients")

    # Create number inputs for coefficients
    new_coefficients = []
    for i in range(st.session_state.num_coefficients):
        value = st.number_input(
            f"Coefficient a_{i + 1} (x_{i + 1})",
            min_value=-5.0,
            max_value=5.0,
            value=float(st.session_state.user_coefficients[i]),
            step=0.1,
            format="%.3f",
            key=f"coef_{i}_{st.session_state.level}",
        )
        new_coefficients.append(value)

    # Intercept number input
    intercept = st.number_input(
        "Intercept b",
        min_value=-3.0,
        max_value=3.0,
        value=float(st.session_state.user_coefficients[-1]),
        step=0.1,
        format="%.3f",
        key=f"intercept_{st.session_state.level}",
    )
    new_coefficients.append(intercept)

    # Update coefficients and force rerun if changed
    if st.session_state.user_coefficients != new_coefficients:
        st.session_state.user_coefficients = new_coefficients

        # Recalculate R² with new coefficients
        y_pred = make_predictions(
            st.session_state.data_X, st.session_state.user_coefficients
        )
        st.session_state.current_r2 = calculate_r2(st.session_state.data_y, y_pred)

        # Check for level completion with new R²
        if (
            st.session_state.current_r2 >= st.session_state.r2_threshold
            and not st.session_state.show_success
        ):
            st.session_state.show_success = True

        st.rerun()


# Show success dialog if applicable
@st.dialog("🎉 Level Complete!")
def success_dialog():
    st.write("**Excellent! You've achieved R² ≥ 0.95!**")
    st.write(
        f"You successfully found the coefficients for level {st.session_state.level}."
    )

    if st.button("Next Level →", type="primary"):
        st.session_state.level += 1
        st.session_state.num_coefficients += 1
        st.session_state.init_level = True
        st.session_state.show_success = False
        st.rerun()


if st.session_state.show_success:
    st.balloons()  # Celebration effect
    success_dialog()


# Footer with instructions
st.markdown("---")
st.markdown("""
### 📖 How to Play:
1. **Adjust the number inputs** to change the coefficient values
2. **Watch the plot update** in real-time as you modify the coefficients
3. **Green dots** represent the true data points
4. **Blue dots** show your model's predictions
5. **Red lines** indicate the error between true and predicted values
6. **Achieve R² ≥ 0.95** to progress to the next level with more coefficients!

This challenge demonstrates why manual coefficient tuning becomes increasingly difficult as the number of parameters grows,
highlighting the importance of optimization algorithms like gradient descent in machine learning.
""")
