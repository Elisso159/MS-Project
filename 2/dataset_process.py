import pandas as pd


class ProcessingData:
	def __init__(self, dataset):
		self.df=pd.read_csv(dataset)

		self.fix_datetime()
		self.check_empty_fields()
		self.sort_data()


	def fix_datetime(self):
		if "pickup_datetime" in self.df.columns:
			self.df["pickup_datetime"]=pd.to_datetime(self.df["pickup_datetime"], errors="coerce")

		if "propoff_datetime" in self.df.columns:
			self.df["dropoff_datetime"]=pd.to_datetime(self.df["dropoff_datetime"], errors="coerce")

		#Calculate dropoff datetime if it doesn't exists
		elif "trip_duration" in self.df.columns and "pickup_datetime" in self.df.columns:
			self.df["dropoff_datetime"]=self.df["pickup_datetime"]+pd.to_timedelta(self.df["trip_duration"], unit="s")
		

	def check_empty_fields(self):
		if self.df.isnull().sum().any():
			self.df = self.df.dropna()
		

	def sort_data(self):
		cols =[j for j in ["pickup_datetime", "dropoff_datetime"] if j in self.df.columns]

		if not cols:
			print("Columns not found")
			return

		self.df=self.df.sort_values(by=cols, kind="stable").reset_index(drop=True)

