import argparse, os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_unixtime

def main(input_dir, output_dir):
    spark = SparkSession.builder.appName('weather-transform').getOrCreate()
    df = spark.read.json(os.path.join(input_dir, '*.json'))
    out = df.selectExpr(
        "name as city",
        "dt as ts",
        "main.temp as temp_c",
        "main.pressure as pressure",
        "main.humidity as humidity",
        "wind.speed as wind_speed",
        "weather[0].main as weather_main"
    )
    out = out.withColumn('event_time', from_unixtime(col('ts')))
    os.makedirs(output_dir, exist_ok=True)
    (out.repartition('city')
       .write.mode('overwrite')
       .partitionBy('city')
       .parquet(os.path.join(output_dir, 'parquet')))
    print('Wrote parquet to', os.path.join(output_dir, 'parquet'))
    spark.stop()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input_dir', default='data/raw')
    parser.add_argument('--output_dir', default='data/processed')
    args = parser.parse_args()
    main(args.input_dir, args.output_dir)
