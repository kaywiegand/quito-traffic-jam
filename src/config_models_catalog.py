from sklearn.linear_model import LinearRegression, Lasso, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.compose import TransformedTargetRegressor
import numpy as np

def get_model_menu(menu_type="standard"):
    base_models = {
        "Linear_Base": LinearRegression(),
        "Ridge_Reg": Ridge(alpha=1.0, random_state=42),
        "RF_Standard": RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1),
        "GBM_Standard": GradientBoostingRegressor(n_estimators=300, learning_rate=0.05, max_depth=6, random_state=42),
        "SVR_Vector": SVR(kernel='rbf', C=1.0, epsilon=0.1)
    }

    if menu_type == "log":
        return {f"{name}_Log": TransformedTargetRegressor(
            regressor=model, func=np.log1p, inverse_func=np.expm1
        ) for name, model in base_models.items()}
    
    return base_models

# Die ausgelieferte Konfiguration (siehe src/pipeline.py) steht bewusst NICHT in
# diesem Menue: sie ist das Ergebnis der Suche, nicht ein Kandidat darin. Wer den
# Sweep um sie erweitert, veraendert die 280 Konfigurationen, auf die sich jede
# Zahl in 04_evaluating und im Portfolio bezieht.
