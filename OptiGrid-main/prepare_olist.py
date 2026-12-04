"""Convert Olist public CSVs into OptiGrid historical demand CSV format."""
import argparse
from pathlib import Path
import pandas as pd

def prepare(data_dir: Path, output: Path, top_regions: int = 100):
    orders_path=data_dir/"olist_orders_dataset.csv"
    customers_path=data_dir/"olist_customers_dataset.csv"
    geo_path=data_dir/"olist_geolocation_dataset.csv"
    for path in (orders_path,customers_path,geo_path):
        if not path.exists(): raise FileNotFoundError(f"Required Olist file not found: {path}")
    orders=pd.read_csv(orders_path,usecols=["order_id","customer_id","order_status","order_purchase_timestamp"])
    customers=pd.read_csv(customers_path,usecols=["customer_id","customer_zip_code_prefix"])
    geo=pd.read_csv(geo_path,usecols=["geolocation_zip_code_prefix","geolocation_lat","geolocation_lng"])
    orders["Date"]=pd.to_datetime(orders["order_purchase_timestamp"],errors="coerce").dt.normalize()
    orders=orders[orders["Date"].notna() & ~orders["order_status"].isin(["canceled","unavailable"])]
    customers["customer_zip_code_prefix"]=customers["customer_zip_code_prefix"].astype(str).str.zfill(5).str[:5]
    geo["geolocation_zip_code_prefix"]=geo["geolocation_zip_code_prefix"].astype(str).str.zfill(5).str[:5]
    geo=geo.groupby("geolocation_zip_code_prefix",as_index=False).agg(
        Latitude=("geolocation_lat","median"),Longitude=("geolocation_lng","median"))
    joined=orders.merge(customers,on="customer_id",how="inner").merge(
        geo,left_on="customer_zip_code_prefix",right_on="geolocation_zip_code_prefix",how="inner")
    joined["Neighborhood"]="ZIP "+joined["customer_zip_code_prefix"].astype(str)
    selected=joined["Neighborhood"].value_counts().head(top_regions).index
    joined=joined[joined["Neighborhood"].isin(selected)].copy()
    coordinates=joined.groupby("Neighborhood")[["Latitude","Longitude"]].median()
    daily=joined.groupby(["Date","Neighborhood"],as_index=False).agg(**{"Daily Orders":("order_id","nunique")})
    all_dates=pd.date_range(daily["Date"].min(),daily["Date"].max(),freq="D")
    frames=[]
    for region,group in daily.groupby("Neighborhood"):
        series=group.set_index("Date")["Daily Orders"].reindex(all_dates,fill_value=0)
        frames.append(pd.DataFrame({
            "Date":all_dates,"Neighborhood":region,
            "Latitude":coordinates.loc[region,"Latitude"],
            "Longitude":coordinates.loc[region,"Longitude"],
            "Daily Orders":series.to_numpy()}))
    result=pd.concat(frames,ignore_index=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    result.to_csv(output,index=False)
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data-dir",type=Path,default=Path("data/raw"))
    parser.add_argument("--output",type=Path,default=Path("data/olist_demand_history.csv"))
    parser.add_argument("--top-regions",type=int,default=100)
    args=parser.parse_args()
    result=prepare(args.data_dir,args.output,args.top_regions)
    print(f"Saved {len(result):,} rows for {result['Neighborhood'].nunique()} ZIP regions to {args.output}")
