# <¯ Linear Model Coefficient Challenge

An interactive educational game that demonstrates why manual parameter tuning in machine learning becomes exponentially difficult as the number of parameters grows. Built with Streamlit and designed to highlight the importance of optimization algorithms like gradient descent.

## <® How to Play

1. **Start with Level 1**: Begin with a simple linear model with just one coefficient
2. **Adjust Parameters**: Use the number inputs to modify coefficient values
3. **Watch Real-time Updates**: The plot updates immediately showing your model's predictions vs. true data
4. **Achieve High Accuracy**: Reach R² e 0.95 to unlock the next level
5. **Progress Through Levels**: Each level adds another coefficient, making manual tuning increasingly challenging

## =€ Getting Started

### Prerequisites
- Python 3.13+
- uv (recommended) or pip

### Installation

Using uv (recommended):
```bash
git clone <repository-url>
cd manual_modelling_game
uv install
```

Using pip:
```bash
git clone <repository-url>
cd manual_modelling_game
pip install -e .
```

### Running the Game

```bash
streamlit run app.py
```

The game will open in your browser at `http://localhost:8501`

## <¯ Game Mechanics

### Objective
Find the correct coefficients to achieve R² e 0.95 and progress through levels.

### Progression System
- **Level 1**: 1 coefficient + intercept (2 parameters)
- **Level 2**: 2 coefficients + intercept (3 parameters)
- **Level 3**: 3 coefficients + intercept (4 parameters)
- **Level 4**: 4 coefficients + intercept (5 parameters)
- **Level 5**: 5 coefficients + intercept (6 parameters)

### Coefficient Ranges
- **Coefficients**: -5.0 to 5.0
- **Intercept**: -3.0 to 3.0

All generated coefficients are guaranteed to fall within these ranges to ensure every level is solvable.

## =Ê Visualization Features

### Interactive Plot
- **Green dots**: True data points (sorted by value for clarity)
- **Blue dots**: Your model's predictions
- **Red lines**: Error lines showing prediction accuracy
- **Real-time updates**: Plot refreshes as you adjust coefficients

### Performance Metrics
- **R² Score**: Coefficient of determination showing model fit quality
- **Level Progress**: Current level and advancement status
- **Equation Display**: Shows your current model equation

## <“ Educational Value

This game demonstrates several key machine learning concepts:

### 1. **Curse of Dimensionality in Optimization**
As you progress through levels, you'll experience firsthand how adding just one parameter makes manual optimization exponentially more difficult.

### 2. **Importance of Optimization Algorithms**
By Level 3 or 4, most players realize that manual parameter tuning is impractical, highlighting why algorithms like gradient descent are essential.

### 3. **Model Fitting and R² Score**
Learn to interpret the coefficient of determination (R²) as a measure of how well your model fits the data.

### 4. **Linear Regression Fundamentals**
Understand how linear models work: `y = ax + a‚x‚ + ... + a™x™ + b`

## =' Technical Details

### Architecture
- **Frontend**: Streamlit for interactive web interface
- **Visualization**: Plotly for responsive, interactive plots
- **Computation**: NumPy for efficient mathematical operations
- **Data Generation**: Synthetic datasets with controlled parameters

### Performance Optimizations
- **Pre-sorted data**: Data is sorted once at generation for smooth visualization
- **Vectorized operations**: NumPy matrix operations for fast predictions
- **Efficient plotting**: Single multi-line traces instead of individual shapes
- **Smart recalculation**: R² only computed when coefficients actually change

### Key Functions
- `generate_coefficients()`: Creates bounded random coefficients
- `generate_data()`: Generates and sorts synthetic dataset
- `make_predictions()`: Vectorized prediction computation
- `calculate_r2()`: R-squared score calculation
- `create_plot()`: Optimized Plotly visualization

## <¨ Features

### User Experience
-  **Modal Success Dialog**: Celebratory popup with balloons when achieving goals
-  **Precise Controls**: Number inputs for exact coefficient values
-  **Real-time Feedback**: Immediate visual updates and R² calculation
-  **Progress Tracking**: Clear level progression and objectives

### Educational Design
-  **Progressive Difficulty**: Gradual increase in complexity
-  **Visual Learning**: Immediate feedback through interactive plots
-  **Bounded Search Space**: Prevents impossible scenarios
-  **Clear Objectives**: Explicit goals and success criteria

## > Contributing

This is an educational project. Ideas for improvements:

- Additional optimization challenges (ridge regression, polynomial features)
- Different visualization modes (3D plots for higher dimensions)
- Scoring system based on time or number of attempts
- Hint system for struggling players
- Export functionality for sharing results

## =Ü License

This project is open source and available under the MIT License.

## <¯ Learning Outcomes

After playing this game, users should understand:

1. **Why manual parameter tuning doesn't scale** - Each additional parameter makes the search space exponentially larger
2. **The value of optimization algorithms** - Gradient descent and similar algorithms are not just convenience tools, they're necessities
3. **Linear model mechanics** - How coefficients affect predictions and model fit
4. **R² interpretation** - What constitutes a good model fit in regression problems

---

*Built with d to make machine learning concepts more intuitive and engaging.*