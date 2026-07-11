import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


class ModelTracker:
    def __init__(self):
        self.results = []
        self.models = {}
        self.features = {}

    def add_entry(self, model_name, model_obj, features_name, features_list, y_true, y_pred, description=""):
        """
        Trackt Metriken, Modell-Objekt, Features und eine Beschreibung.
        """
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        
        # 1. Metriken und Infos speichern
        self.results.append({
            'Model': model_name,
            'Features Name': features_name,
            'Features Count': len(features_list),
            'Features': ", ".join(features_list),
            'MAE': round(mae, 2),
            'RMSE': round(rmse, 2),
            'R2': round(r2, 4),
            'Description': description
        })
        
        # 2. Modell- und Features- Objekte sichern
        self.models[model_name] = model_obj
        self.features[features_name] = features_list

        print(f"✅ '{model_name}' with '{features_name}' registriert.")

    def get_results(self):
        """Gibt die Tabelle zurück (ohne die lange Feature-Liste für bessere Lesbarkeit)."""
        df = pd.DataFrame(self.results).sort_values(by='MAE')
        # Wir zeigen in der Schnellansicht nur die wichtigsten Spalten
        cols = ['Model', 'MAE', 'RMSE', 'R2', 'Features Name',  'Features Count',  'Features', 'Description']
        return df[cols]

    def get_full_details(self, model_name):
        """Zeigt alle Details inklusive der Feature-Liste für ein Modell."""
        df = pd.DataFrame(self.results)
        return df[df['Model'] == model_name].T

    def list_models(self):
        """Gibt eine Liste aller registrierten Modellnamen zurück."""
        return list(self.models.keys())

    def list_features(self):
        """Gibt eine Liste aller registrierten Feature-Listen zurück."""
        return list(self.features.keys())



