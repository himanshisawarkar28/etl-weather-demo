import argparse, os
import pandas as pd
from sqlalchemy import create_engine
import glob

def parquet_to_postgres(parquet_dir, pg_uri, table_name='weather'):
    files = glob.glob(os.path.join(parquet_dir, '**/*.parquet'), recursive=True)
    if not files:
        print('No parquet files found in', parquet_dir)
        return
    dfs = []
    for f in files:
        try:
            df = pd.read_parquet(f)
            dfs.append(df)
        except Exception as e:
            print('read_parquet error', f, e)
    if not dfs:
        print('No data loaded')
        return
    full = pd.concat(dfs, ignore_index=True)
    engine = create_engine(pg_uri)
    full.to_sql(table_name, engine, if_exists='replace', index=False)
    print('Wrote', len(full), 'rows to', table_name)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input_dir', default='data/processed/parquet')
    parser.add_argument('--pg_uri', default='postgresql://postgres:postgres@localhost:5432/weather')
    args = parser.parse_args()
    parquet_to_postgres(args.input_dir, args.pg_uri)
