# SECOM Analytics — Frontend

A Streamlit dashboard for semiconductor yield monitoring and process analysis using the UCI SECOM dataset.

## Features

- CSV file upload
- Manufacturing yield overview
- Weekly defect rate visualization
- Top 10 candidate process features
- Data quality report
- Invalid input error handling

## Technology Stack

- Streamlit
- Pandas
- Plotly
- Requests
- Docker

## Backend

https://github.com/ian90322-sketch/3R-package

The frontend communicates with the FastAPI backend through `POST /predict`. All statistical calculations are performed by the backend.

## Run the Application

Clone the backend repository and run:

```bash
docker compose up --build
```

Open http://localhost:8501.

## Dataset

https://archive.ics.uci.edu/dataset/179/secom

## Project

3R Course Final Project