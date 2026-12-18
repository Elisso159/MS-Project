import os
import pandas as pd

class DataRetrieval:
	def __init__(self, ds):
		self.df= pd.read_csv(ds)
		self.fix_datetime()
		self.check_empty_fields()

	def fix_datetime(self):
		self.df = self.df.dropna(subset=['pickup_datetime', 'dropoff_datetime'])

		self.df['pickup_datetime'] = pd.to_datetime(self.df['pickup_datetime'])
		self.df['dropoff_datetime']=pd.to_datetime(self.df['dropoff_datetime'])
		

	def check_empty_fields(self):
		if self.df.isnull().sum().any():
			self.df = self.df.dropna()
		



