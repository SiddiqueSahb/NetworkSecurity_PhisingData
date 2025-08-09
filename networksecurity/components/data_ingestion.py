from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging
from networksecurity.entity.config_entity import DataIngestionConfig
from networksecurity.entity.artifact_entity import DataIngestionArtifact

import os, sys
import numpy as np
import pandas as pd
import pymongo
from typing import List

from sklearn.model_selection import train_test_split

from dotenv import load_dotenv
load_dotenv()

MONGO_DB_URL = os.getenv("MONGO_DB_URL")

class DataIngestion:
    def __init__(self,data_ingestion_config:DataIngestionConfig):
        try:
            self.data_ingestion_config = data_ingestion_config
        except Exception as e:
            raise NetworkSecurityException(e,sys)

    """
    Read data from mongo db and save it to pandas dataframe
    """
    def export_collection_as_dataframe(self):
        try:
            database_name = self.data_ingestion_config.database_name
            collection_name = self.data_ingestion_config.collection_name
            self.mongo_client = pymongo.MongoClient(MONGO_DB_URL)
            collection = self.mongo_client[database_name][collection_name]
            df = pd.DataFrame(list(collection.find()))
            #when we read data from mongo db, it contains _id column, so we need to drop it
            if "_id" in df.columns.to_list():
                df = df.drop(columns=["_id"],axis=1)
            df.replace({"na":np.nan},inplace=True)    
            return df
        except Exception as e:
            raise NetworkSecurityException(e,sys)

    """
    Save dataframe to feature store
    """        
    def export_data_into_feature_store(self,dataframe:pd.DataFrame):
        try:
            #feature store file path is the path where we will store the feature store
            feature_store_file_path = self.data_ingestion_config.feature_store_file_path
            #create directory
            dir_path = os.path.dirname(feature_store_file_path)
            os.makedirs(dir_path,exist_ok=True)
            #save dataframe to feature store file path
            dataframe.to_csv(feature_store_file_path,index=False,header=True)
            return dataframe
        except Exception as e:
            raise NetworkSecurityException(e,sys)


    """
    Split data into train and test
    """""
    def split_data_as_train_test(self,dataframe:pd.DataFrame):
        try:
            train_set,test_set = train_test_split(dataframe,test_size=self.data_ingestion_config.train_test_split_ratio)
            logging.info(f"Splitting data into train and test")
            logging.info("Exited split_data_as_train_test method of DataIngestion class")
            dir_path = os.path.dirname(self.data_ingestion_config.training_file_path)
            os.makedirs(dir_path,exist_ok=True)
            logging.info(f"Exporting train and test file path.")
            train_set.to_csv(self.data_ingestion_config.training_file_path,index=False,header=True)
            test_set.to_csv(self.data_ingestion_config.testing_file_path,index=False,header=True)
            logging.info(f"Exported train and test file path.")
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
        

    def initiate_data_ingestion(self):
        try:
            #This function will read data from mongo db and save it to pandas dataframe
            dataframe = self.export_collection_as_dataframe()
            #This function will save the dataframe to the feature store
            dataframe = self.export_data_into_feature_store(dataframe)
            #This function will split the dataframe into train and test
            self.split_data_as_train_test(dataframe)

            self.dataingestionartifact = DataIngestionArtifact(
                train_file_path=self.data_ingestion_config.training_file_path,
                test_file_path=self.data_ingestion_config.testing_file_path
            )
            return self.dataingestionartifact
        except Exception as e:
            raise NetworkSecurityException(e,sys)      

