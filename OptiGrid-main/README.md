# 📍 OptiGrid

Run:https://thinkstack-aecthiefwfl6yxftnb9jgt.streamlit.app/

## Warehouse Location Optimization Platform

OptiGrid is a warehouse location optimization platform that uses **geographic location and neighborhood order demand** to identify warehouse locations that minimize order-weighted delivery distance.

## 🚀 Problem Statement

E-commerce companies serve multiple neighborhoods with different order volumes and geographic locations. Choosing warehouse locations manually can result in inefficient delivery routes and increased delivery distance.

OptiGrid addresses this problem by analyzing neighborhood locations and daily order demand to determine suitable warehouse locations and assign neighborhoods to the nearest optimized warehouse.

## 💡 Solution

OptiGrid:

1. Accepts neighborhood names, geographic coordinates, and daily order demand.
2. Accepts the number and locations of existing warehouses.
3. Calculates distances using the **Haversine formula**.
4. Assigns each neighborhood to its nearest warehouse.
5. Calculates the current order-weighted delivery distance.
6. Evaluates possible warehouse combinations based on neighborhood locations.
7. Selects the warehouse combination with the minimum order-weighted delivery distance.
8. Reassigns neighborhoods to the optimized warehouses.
9. Compares the current and optimized delivery distances.
10. Displays optimized locations and assignments on a map.

## ✨ Features

- 📍 Neighborhood location input
- 📦 Daily order demand input
- 🏭 Multiple warehouse support
- 📏 Geographic distance calculation
- 🎯 Demand-weighted warehouse optimization
- 🔗 Neighborhood-to-warehouse assignment
- 📊 Current vs. optimized delivery-distance comparison
- 🗺️ Interactive map visualization
- 📈 Percentage reduction in weighted delivery distance

## 🧠 Optimization Approach

OptiGrid uses a **discrete warehouse location optimization approach**.

Neighborhood locations are treated as candidate warehouse locations. For a selected number of warehouses, OptiGrid evaluates possible combinations of candidate locations.

For each combination, the algorithm:

- Calculates the distance from every neighborhood to each selected warehouse.
- Assigns each neighborhood to its nearest warehouse.
- Multiplies the nearest distance by that neighborhood's daily order demand.
- Sums these values to obtain the total order-weighted delivery distance.

The combination with the lowest total value is selected as the optimized warehouse configuration.

### Objective

```text
Total Weighted Delivery Distance = Σ (Distance × Daily Orders)
```

This gives higher-demand neighborhoods greater importance during optimization.

## 📐 Distance Calculation

OptiGrid uses the Haversine formula to calculate the approximate great-circle distance between two geographic coordinates.

Distance is represented in kilometers.

## 🛠️ Technology Stack

- Python
- Streamlit
- Pandas
- scikit-learn (Random Forest demand forecasting)
- Python `math` module
- Python `itertools` module

## ▶️ How to Run
1) you can use below link to directly run the app
https://thinkstack-aecthiefwfl6yxftnb9jgt.streamlit.app/

## 📊 Example Result

Using a sample set of five Bengaluru neighborhoods and two warehouses, OptiGrid produced:

```text
Current weighted delivery distance: 3634.40 order-km
Optimized weighted delivery distance: 1659.21 order-km
Reduction: 1975.19 order-km
Percentage reduction: 54.35%
```

These values demonstrate the result for the sample input used during testing and are not intended as a general performance claim.

## 🔮 Future Improvements

- Warehouse capacity constraints
- Maximum service radius
- Vehicle types and delivery costs
- Fuel-cost estimation
- Traffic-aware travel times
- Dynamic demand changes
- Larger datasets and more scalable optimization algorithms
- Warehouse candidates at locations other than existing neighborhoods

## 🤖 AI Assistance Disclosure

AI assistants were used during development for code assistance, debugging, programming explanations, and UI guidance.

The team was responsible for the project’s problem understanding, algorithm selection, integration, testing, and final implementation decisions.

## 👥 Team
Thinkstack — OptiGrid

Built for the VECTOR theme.

## 📄 Project Status

OptiGrid is a working prototype demonstrating demand-aware warehouse location optimization and delivery-distance comparison.


## 🤖 Machine Learning: Random Forest Demand Forecasting

OptiGrid includes a supervised-learning module that predicts next-day orders per neighborhood using a `RandomForestRegressor`.

1. Upload historical data with columns `Date`, `Neighborhood`, `Latitude`, `Longitude`, and `Daily Orders`.
2. The app creates daily series and derives calendar features, previous-day demand, seven-day lag demand, and the previous seven-day mean.
3. A Random Forest pipeline learns demand patterns. Neighborhood names are one-hot encoded.
4. The app evaluates on a chronological holdout period and reports MAE and RMSE.
5. If forecast region names match the current app neighborhoods, the user can apply predicted daily orders to the existing warehouse optimizer.
6. Warehouse placement itself remains the existing Haversine-distance and exhaustive-search optimization.

### Public dataset: Olist Brazilian E-Commerce

Download the [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), extract its CSV files, and run:

```bash
python prepare_olist.py --data-dir ./data/raw --output ./data/olist_demand_history.csv
```

The script uses the orders, customers, and geolocation files and keeps the 100 highest-volume postal-code regions by default. The dataset contains historical Brazilian orders (2016–2018) and is licensed CC BY-NC-SA 4.0.

**Geographic limitation:** Olist is Brazilian historical data, not Bengaluru data. Do not present its forecasts as current Bengaluru demand. For forecasts to be applied to the Bengaluru demo, upload historical demand for the same Bengaluru neighborhood names and coordinates. The app intentionally refuses to apply forecasts when region names do not match.

Install dependencies with `pip install -r requirements.txt`.
