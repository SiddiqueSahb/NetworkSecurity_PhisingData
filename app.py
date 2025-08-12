# --------------------
# Import required libraries
# --------------------
import sys
import os
import certifi  # Provides access to Mozilla’s CA Bundle for SSL verification
import pandas as pd  # Data manipulation and analysis
import pymongo  # MongoDB client

from dotenv import load_dotenv  # To load environment variables from a .env file
from fastapi.middleware.cors import CORSMiddleware  # Enables Cross-Origin Resource Sharing (CORS)
from fastapi import FastAPI, File, UploadFile, Request  # FastAPI core classes for building the app
from fastapi.responses import Response  # For returning raw HTTP responses
from starlette.responses import RedirectResponse  # To redirect users to another endpoint
from fastapi.templating import Jinja2Templates  # For rendering HTML templates with data
from uvicorn import run as app_run  # ASGI server for running FastAPI

# Import custom modules from the NetworkSecurity package
from networksecurity.exception.exception import NetworkSecurityException  # Custom exception class
from networksecurity.logging.logger import logging  # Custom logger
from networksecurity.pipeline.training_pipeline import TrainingPipeline  # Custom ML training pipeline
from networksecurity.utils.main_utils.utils import load_object  # Utility function to load saved objects
from networksecurity.utils.ml_utils.model.estimator import NetworkModel  # Custom wrapper for ML model
from networksecurity.constant.training_pipeline import (
    DATA_INGESTION_COLLECTION_NAME,  # MongoDB collection name
    DATA_INGESTION_DATABASE_NAME  # MongoDB database name
)

# --------------------
# Load environment variables from .env file
# --------------------
load_dotenv()
mongo_db_url = os.getenv("MONGODB_URL_KEY")  # Get MongoDB connection string from .env
print("MongoDB URL:", mongo_db_url)

# --------------------
# Connect to MongoDB database
# --------------------
ca = certifi.where()  # Get certificate authority path for secure connection
client = pymongo.MongoClient(mongo_db_url, tlsCAFile=ca)  # Create MongoDB client with SSL
database = client[DATA_INGESTION_DATABASE_NAME]  # Select database
collection = database[DATA_INGESTION_COLLECTION_NAME]  # Select collection

# --------------------
# Initialize FastAPI app
# --------------------
app = FastAPI()

# Configure CORS (allow requests from any origin)
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------
# Set up Jinja2 templates for HTML rendering
# --------------------
templates = Jinja2Templates(directory="./templates")

# --------------------
# API Routes
# --------------------

@app.get("/", tags=["authentication"])
async def index():
    """
    Redirect the root URL to the FastAPI Swagger API documentation (/docs)
    """
    return RedirectResponse(url="/docs")

@app.get("/train")
async def train_route():
    """
    API endpoint to start the machine learning model training pipeline.
    """
    try:
        train_pipeline = TrainingPipeline()  # Initialize training pipeline
        train_pipeline.run_pipeline()  # Execute training
        return Response("Training is successful")  # Return success message
    except Exception as e:
        # Wrap error in custom exception class for logging and consistent error handling
        raise NetworkSecurityException(e, sys)

@app.post("/predict")
async def predict_route(request: Request, file: UploadFile = File(...)):
    """
    API endpoint to make predictions using uploaded CSV file.
    """
    try:
        # Step 1: Load the uploaded CSV file into a DataFrame
        df = pd.read_csv(file.file)


        # Step 2: Load the saved preprocessing pipeline and trained model
        preprocessor = load_object("final_model/preprocessor.pkl")
        final_model = load_object("final_model/model.pkl")

        # Step 3: Create model object with preprocessor and model
        network_model = NetworkModel(preprocessor=preprocessor, model=final_model)

        # Step 4: Generate predictions
        y_pred = network_model.predict(df)

        # Step 5: Add predictions as a new column in the DataFrame
        df['predicted_column'] = y_pred

        # Step 6: Save prediction results to a CSV file
        df.to_csv('prediction_output/output.csv', index=False)

        # Step 7: Convert DataFrame to HTML table format
        table_html = df.to_html(classes='table table-striped')

        # Step 8: Render results using HTML template
        return templates.TemplateResponse("table.html", {"request": request, "table": table_html})

    except Exception as e:
        # Return error response using custom exception handling
        raise NetworkSecurityException(e, sys)
        

# --------------------
# Main entry point to run the app
# --------------------
if __name__ == "__main__":
    app_run(app, host="0.0.0.0", port=8000)  # Run FastAPI app on localhost:8000
