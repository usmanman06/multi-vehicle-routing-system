# Multi Vehicle Route Optimization System

A Streamlit-based Operations Research web application for optimizing multi-vehicle delivery routes using Gurobi and Vehicle Routing Problem (VRP) optimization techniques.

## Features

* Multi-vehicle route optimization
* CSV dataset upload support
* Dynamic truck and capacity selection
* Interactive route visualization using Folium
* Depot and customer mapping
* Route analytics and optimization summary
* Real-world geographic routing visualization

## Technologies Used

* Python
* Gurobi Optimizer
* Streamlit
* Pandas
* NumPy
* Folium

## Problem Solved

This project solves a Capacitated Vehicle Routing Problem (CVRP), where multiple delivery vehicles must efficiently serve customers while minimizing total travel distance and respecting truck capacity constraints.

## Dashboard Features

* Upload custom delivery datasets
* Optimize routes dynamically
* Visualize truck routes on interactive maps
* Analyze optimized logistics performance

## Files Included

* `app.py` — Streamlit application
* `requirements.txt` — project dependencies
* Sample CSV datasets
* Demo video
* README documentation

## Sample Dataset Format

| id | name      | lat     | lon     | demand |
| -- | --------- | ------- | ------- | ------ |
| 0  | Depot     | 23.2599 | 77.4126 | 0      |
| 1  | Customer1 | 23.2330 | 77.4343 | 4      |

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run Streamlit app:

```bash
streamlit run app.py
```

## Demo Preview

<img width="664" height="454" alt="image" src="https://github.com/user-attachments/assets/11491632-2d76-45fa-8761-9b4c5a32b40b" />


## Future Improvements

* Real road-network routing
* KMeans customer clustering
* Route balancing constraints
* Traffic-aware optimization
* Deployment on Streamlit Cloud
