import pandas as pd
from dataset_process import ProcessingData
from bisect import bisect_left
from datetime import datetime

#Interval with trip id
class Interval:
	def __init__(self, low: datetime, high: datetime, id=None):
		self.low=low
		self.high=high
		self.id=id

	def check_intersection(self, other_interval):
		return self.low <=other_interval.high and other_interval.low<=self.high

	def contains_point(self, date_time):
		return self.low<=date_time<=self.high

#Node with id
class Node:
	def __init__(self, interval:Interval, id):
		self.interval=interval
		self.max_high=interval.high
		self.id=id
		self.left=None
		self.right=None


class IntervalTree:
	def __init__(self, dataset, limit):
		proc_dt=ProcessingData(dataset)
		self.data=proc_dt.df.head(limit).reset_index(drop=True)
		self.root=None

		self.addIntervals()

#-------------------------Insertion------------------------
	def insertNode(self, node:Node, interval:Interval, id):
		if node is 	None:
			return Node(interval, id)

		if interval.low < node.interval.low:
			node.left = self.insertNode(node.left, interval, id)

		else:
			node.right=self.insertNode(node.right, interval, id)

		if interval.high > node.max_high:
			node.max_high=interval.high

		return node


	def addIntervals(self):
		for _, row in self.data.iterrows():
			pick_dt=row["pickup_datetime"]
			drop_dt=row["dropoff_datetime"]

			if pick_dt is None or drop_dt is None:
				continue

			interval = Interval(pick_dt, drop_dt, id=row["id"])
			self.root=self.insertNode(self.root, interval, row["id"])



#--------------------------Search---------------------------------
	def listIntervals(self, k, x):
		result=[]
		current = x

		while current is not None:
			if current.interval.contains_point(k):
				result.append(current.interval)

			if current.left is not None and current.left.max_high >=k:
				current = current.left
			else:
				current=current.right

		return result


#-----------------------Delete--------------------------------
	def get_successor(self, node:Node):
		while node.left is not None:
			node=node.left 

		return node 


	def set_maxHigh(self, node:Node):
		high =node.interval.high

		if node.left is not None and node.left.max_high>high:
			high=node.left.max_high

		if node.right is not None and node.right.max_high>high:
			high=node.right.max_high

		node.max_high=high


	def deleteInterval(self, node:Node, low:datetime, id=None):
		if node is None:
			return None

		#The node is in the left subtree
		if low < node.interval.low:
			node.left = self.deleteInterval(node.left, low, id)

		#The node is in the right subtree
		elif low > node.interval.low:
			node.right=self.deleteInterval(node.right, low, id)

		elif id is not None and node.id!=id:
			node.right=self.deleteInterval(node.right, low, id)

		else:
			if node.left is None:
				return node.right

			if node.right is None:
				return node.left

			#Find the minimum successor
			successor=self.get_successor(node.right)

			node.interval = successor.interval 
			node.id = successor.id 
			node.right = self.deleteInterval(node.right, successor.interval.low, successor.id)

		self.set_maxHigh(node)
		return node
	