import os

from logger import get_logger

logger = get_logger(__name__)

def load_data(df, path="data/processed/selic_processed.csv"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    logger.info(f"Dados salvos em: {path}")
