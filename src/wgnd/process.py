from .printing import print_header, print_title, print_footer, print_seperator
from .inspect import inspect_split_consistency
from sklearn.model_selection import train_test_split
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def split_train_test(df_train, TARGET): 

    print_header('Data Train Test Split')
    print()
    
    # Target Inspection
    print_title('Target Curve in df_train')
    sns.histplot(df_train[TARGET], bins=50, kde=True)
    plt.title('Verteilung der Wartezeit (wait_sec)')
    plt.show()
    
    print_title('Target Statistic in df_train')
    print(df_train[TARGET].describe())
    print_seperator()
    
    # SPLIT
    features = df_train.drop(columns=[TARGET])
    target = df_train[TARGET]
    features_train, features_test, target_train, target_test = train_test_split(
        features, 
        target, 
        test_size=0.2, 
        random_state=42
    )
    
    print_title('Split Shapes')
    print(f"Train {features_train.shape}")
    print(f"Test  {features_test.shape}")
    print_seperator()
    
    print_title('Consistency & Distribution Check')
    inspect_split_consistency(df_train[TARGET], target_train, target_test)

    return features_train, features_test, target_train, target_test





def save_split_data(features_train, features_test, target_train, target_test, folder='../data/'):
    """
    Speichert die vier Split-Objekte als Parquet-Dateien ab.
    Konvertiert Targets (Series) automatisch in DataFrames für Parquet-Kompatibilität.
    """
    # Ordner erstellen, falls er nicht existiert
    output_dir = Path(folder)
    output_dir.mkdir(parents=True, exist_ok=True)

    print_title('Export to parquet')


    # Mapping für die Dateien
    data_map = {
        'features_train.parquet': features_train,
        'features_test.parquet': features_test,
        'target_train.parquet': target_train.to_frame() if isinstance(target_train, pd.Series) else target_train,
        'target_test.parquet': target_test.to_frame() if isinstance(target_test, pd.Series) else target_test
    }
    
    for filename, data in data_map.items():
        file_path = output_dir / filename
        data.to_parquet(file_path, index=True) # Index mitspeichern (wichtig für 'id')
        print(f"File:'{file_path}'")

    print("---")
    print(f"Split-Daten erfolgreich in '{folder}' gespeichert.")
    print_seperator()



def load_split_data(folder='../data/'):
    """
    Lädt die vier Parquet-Dateien und gibt sie in der richtigen Reihenfolge zurück.
    Konvertiert die Targets zurück in Pandas Series.
    """
    input_dir = Path(folder)
    
    ft_train = pd.read_parquet(input_dir / 'features_train.parquet')
    ft_test  = pd.read_parquet(input_dir / 'features_test.parquet')
    tg_train = pd.read_parquet(input_dir / 'target_train.parquet').iloc[:,0]
    tg_test  = pd.read_parquet(input_dir / 'target_test.parquet').iloc[:,0]
    
    print(f"🚀 Daten aus '{folder}' geladen.\n\nShapes: \nTrain {ft_train.shape} \nTest {ft_test.shape}")
    return ft_train, ft_test, tg_train, tg_test






