import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

class DatasetRegistry:
    def __init__(self, storage_path="registry.json"):
        self.storage_path = storage_path
        self.registry = self._load_registry()

    def _load_registry(self):
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        return self._get_initial_data()

    def _get_initial_data(self):
        # Default mock data
        now = datetime.now()
        data = {
            "Customer_Churn_Gold": [
                {
                    "version": "v1.0.0",
                    "timestamp": (now - timedelta(days=30)).isoformat(),
                    "num_rows": 10000,
                    "num_features": 25,
                    "target_column": "churn",
                    "hash": "8a3f2b1c",
                    "summary": "Initial baseline dataset",
                    "metrics": {"missing_pct": 2.1, "class_balance": 0.15}
                },
                {
                    "version": "v1.1.0",
                    "timestamp": (now - timedelta(days=15)).isoformat(),
                    "num_rows": 12500,
                    "num_features": 28,
                    "target_column": "churn",
                    "hash": "4f9e7d2a",
                    "summary": "Added social media engagement features",
                    "metrics": {"missing_pct": 1.8, "class_balance": 0.16}
                },
                {
                    "version": "v1.2.0",
                    "timestamp": (now - timedelta(days=2)).isoformat(),
                    "num_rows": 15000,
                    "num_features": 28,
                    "target_column": "churn",
                    "hash": "b2c5d8e1",
                    "summary": "Updated with March 2026 data",
                    "metrics": {"missing_pct": 1.5, "class_balance": 0.18}
                }
            ],
            "Fraud_Detection_Main": [
                {
                    "version": "v2.4.1",
                    "timestamp": (now - timedelta(days=5)).isoformat(),
                    "num_rows": 500000,
                    "num_features": 112,
                    "target_column": "is_fraud",
                    "hash": "9d1f3e2b",
                    "summary": "Quarterly fraud pattern refresh",
                    "metrics": {"missing_pct": 0.5, "class_balance": 0.02}
                }
            ]
        }
        self._save_registry(data)
        return data

    def _save_registry(self, data):
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=4)

    def add_version(self, dataset_name, version, summary, num_rows, num_features, metrics):
        if dataset_name not in self.registry:
            self.registry[dataset_name] = []
        
        new_entry = {
            "version": version,
            "timestamp": datetime.now().isoformat(),
            "num_rows": num_rows,
            "num_features": num_features,
            "summary": summary,
            "hash": os.urandom(4).hex(),
            "metrics": metrics
        }
        self.registry[dataset_name].insert(0, new_entry) # Add to start for latest first
        self._save_registry(self.registry)

    def get_datasets(self):
        return list(self.registry.keys())

    def get_versions(self, dataset_name):
        return self.registry.get(dataset_name, [])

    def compare_versions(self, dataset_name, v1_name, v2_name):
        versions = self.registry.get(dataset_name, [])
        v1 = next((v for v in versions if v['version'] == v1_name), None)
        v2 = next((v for v in versions if v['version'] == v2_name), None)
        return v1, v2
