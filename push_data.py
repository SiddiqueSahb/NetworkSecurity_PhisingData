from networksecurity.logging.logger import logging  # Custom logging module
import os
import sys
import json

from dotenv import load_dotenv  # Used to load environment variables from .env file

# Load the environment variables (like MongoDB URL) from the .env file
load_dotenv()

# Fetch MongoDB URL from environment variable
MONGO_DB_URL = os.getenv("MONGO_DB_URL")

print(MONGO_DB_URL)  # Optional print to verify MongoDB URL is loaded

# certifi provides the path to Mozilla's root certificates to validate MongoDB's SSL
import certifi
ca = certifi.where()

import pandas as pd
import numpy as np
import pymongo
from networksecurity.exception.exception import NetworkSecurityException  # Custom exception class
from networksecurity.logging.logger import logging  # Reimport for redundancy (optional)

# Class to handle network data extraction and MongoDB insertion
class NetworkDataExtract():
    def __init__(self):
        try:
            pass  # Initialization is empty for now; any setup can be done here
        except Exception as e:
            raise NetworkSecurityException(e, sys)  # Raise custom exception if any error occurs

    # Method to convert CSV data to JSON (list of dicts)
    def csv_to_json(self,file_path):
        try:
            data = pd.read_csv(file_path)  # Read CSV using pandas
            data.reset_index(drop=True, inplace=True)  # Reset index to clean up the DataFrame
            records = list(json.loads(data.T.to_json()).values())  # Convert DataFrame to JSON records (list of dicts)
            return records  # Return list of records
        except Exception as e:
            raise NetworkSecurityException(e, sys)  # Raise exception on failure

    # Method to insert data into MongoDB
    def insert_data_to_mongodb(self, records, database, collection):
        try:
            self.database = database  # Store database name
            self.collection = collection  # Store collection name
            self.records = records  # Store the list of records

            # Create a MongoDB client
            self.mongo_client = pymongo.MongoClient(MONGO_DB_URL)

            # Connect to specified database
            self.database = self.mongo_client[self.database]

            # Connect to specified collection
            self.collection = self.database[self.collection]

            # Insert all records into the MongoDB collection
            self.collection.insert_many(self.records)

            # Log success message
            logging.info(f"Data inserted successfully into {collection} collection")
        except Exception as e:
            raise NetworkSecurityException(e, sys)  # Raise exception on failure

# Main execution block
if __name__ == "__main__":
    FILE_PATH = "Network_Data/phisingData.csv"  # Path to your CSV file
    database = "Network_Security"  # MongoDB database name
    collection = "NetworkData"  # MongoDB collection name

    network_data_extract = NetworkDataExtract()  # Create object of the class

    # Call csv_to_json with the file path (you'll need to bind file_path attribute dynamically)
    records = network_data_extract.csv_to_json(file_path=FILE_PATH)

    # Insert records into MongoDB
    network_data_extract.insert_data_to_mongodb(records, database, collection)

    print("Data inserted successfully into MongoDB")  # Success message
