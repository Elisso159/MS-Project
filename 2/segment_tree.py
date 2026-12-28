import pandas as pd
from dataset_process import ProcessingData
from bisect import bisect_left
from datetime import datetime

class Node:
	def __init__(self, left_dt = None, right_dt=None, val=0):
		self.left_dt=left_dt
		self.right_dt=right_dt
		self.sum=0
		self.lazy=0
		self.val=val
		self.id: set=set()


class SegmentTree:
	def __init__(self, dataset):
		proc_dt =ProcessingData(dataset)
		self.array = proc_dt.df.head(50).reset_index(drop=True) 

		if "id" not in self.array.columns:
			self.array["id"]=self.array.index

		self.cordinates:list[datetime]=[]
		self.n=0
		self.sTree: list[Node]=[]

		self.build(self.cordinates, self.n)


	def bucket(self)->list[datetime]:
		points: set[datetime]=set()

		if "pickup_datetime" in self.array.columns:
			for dt in self.array["pickup_datetime"]:
				points.add(dt.to_pydatetime())

		if "dropoff_datetime" in self.array.columns:
			for dt in self.array["dropoff_datetime"]:
				points.add(dt.to_pydatetime())

		self.cordinates=sorted(points)
		self.n=len(self.cordinates)

		return self.cordinates


	def buildSegTree(self, tree:list[Node], arr:list[datetime], index, l_range, r_range):
		if l_range == r_range:
			tree[index]=Node(arr[l_range], arr[r_range], val=0)
			return

		mid_idx=l_range + (r_range - l_range)//2
		self.buildSegTree(tree, arr,2*index +1, l_range, mid_idx)
		self.buildSegTree(tree, arr, 2*index +2, mid_idx +1, r_range)

		l_node=tree[2*index+1]
		r_node=tree[2*index+2]
		tree[index]=Node(arr[l_range], arr[r_range], val=min(l_node.val, r_node.val),)
		tree[index].sum=l_node.sum+r_node.sum


	def insert_id(self, idx, l_range, r_range, s_trip, f_trip, id):
		if s_trip > f_trip or r_range < s_trip or l_range > f_trip:
			return

		node=self.sTree[idx]
		if s_trip <= l_range and r_range <= f_trip:
			node.id.add(id)
			return

		mid_idx=l_range + (r_range-l_range)//2
		self.insert_id(2*idx+1, l_range, mid_idx, s_trip, f_trip, id)
		self.insert_id(2*idx+2, mid_idx+1, r_range, s_trip, f_trip, id)


	def build(self, arr:list[datetime], n)->list[Node]:
		self.bucket()
		arr=self.cordinates
		n=self.n

		if self.n==0:
			print("Non valid")
			self.sTree=[]
			return self.sTree

		tree=[Node() for _ in range(4*n)]
		self.buildSegTree(tree, arr, 0, 0, self.n-1)
		self.sTree=tree

		#Insert id
		if "pickup_datetime" in self.array.columns and "dropoff_datetime" in self.array.columns:
			'''print("Columns:", list(self.array.columns))
			print("Rows:", len(self.array), "Coords n:", self.n)
			print("Null datetimes:", self.array["pickup_datetime"].isna().sum(), self.array["dropoff_datetime"].isna().sum())'''
			for _, row in self.array.iterrows():
				p_dt = row["pickup_datetime"]
				d_dt=row["dropoff_datetime"]


				l_idx=bisect_left(self.cordinates, row["pickup_datetime"].to_pydatetime())
				r_idx=bisect_left(self.cordinates, row["dropoff_datetime"].to_pydatetime())

				if l_idx > r_idx :
					l_idx, r_idx = r_idx, l_idx

				#print(row.get("id"), row.get("pickup_datetime"), row.get("dropoff_datetime"), "-> l:", l_idx, "r:", r_idx, "n:", self.n)

				if 0 <= l_idx <= r_idx < self.n:
					self.insert_id(0, 0, self.n-1, l_idx, r_idx, row["id"])
					self.update(0,0, self.n-1, l_idx, r_idx, 1)

		return self.sTree

	def update(self, index, l_range, r_range, s_trip, f_trip, val):
		if l_range > r_range or index>=len(self.sTree):
			return


		node=self.sTree[index]

		if node.lazy!=0:
			node.sum+=(r_range - l_range +1)*node.lazy
			node.val+=node.lazy 

			if l_range!=r_range:
				self.sTree[2*index+1].lazy+=node.lazy
				self.sTree[2*index+2].lazy+=node.lazy
			node.lazy=0

		if s_trip>f_trip or r_range<s_trip or l_range>f_trip:
			return

		if s_trip<=l_range and r_range<=f_trip:
			node.sum+=(r_range - l_range +1)*val
			node.val+=val
			if l_range!=r_range:
				self.sTree[2*index+1].lazy+=val
				self.sTree[2*index+2].lazy+=val
			return

		if l_range==r_range:
			return


		mid = l_range + (r_range - l_range)//2
		self.update(2*index+1, l_range, mid, s_trip, f_trip, val)
		self.update(2*index+2, mid+1, r_range, s_trip, f_trip, val)

		left_sub_arr = self.sTree[2*index+1]
		right_sub_arr= self.sTree[2*index+2]

		node.sum=left_sub_arr.sum + right_sub_arr.sum
		node.val=min(left_sub_arr.val, right_sub_arr.val)


	def delete(self, l_dt:datetime, r_dt:datetime, val=1):
		if self.n==0:
			print("There is no tree")
			return

		if l_dt > r_dt:
			print("Wrong bounds")
			return

		l_index=bisect_left(self.cordinates, l_dt)
		r_index=bisect_left(self.cordinates, r_dt)

		if r_index==self.n or (r_index < self.n and self.cordinates[r_index]>r_dt):
			r_index-=1

		if l_index<self.n and r_index>=0 and l_index<=r_index:
			self.update(0,0,self.n-1, l_index, r_index, -val)


#------------------------Query--------------------------
	def fix_query_dt(self, dt):
		if dt is None:
			return None
		text=str(dt).strip()
		if not text:
			return None
		ts=pd.to_datetime(text, errors="coerce")
		if pd.isna(ts):
			return None
		dt=ts.to_pydatetime()
		return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt

	def get_query(self):
		type_q=input("Choose type of Query (range/stabbing):").strip().lower()

		if type_q == "range":
			pick=input("Give pickup datetime:")
			drop=input("Give dropoff datetime:")

			pick_dt=self.fix_query_dt(pick)
			drop_dt=self.fix_query_dt(drop)

			if pick_dt is None or drop_dt is None:
				print("Wrong input")
				return set()

			if pick_dt > drop_dt:
				print("Invalid input bounds")
				return set()

			l_query=bisect_left(self.cordinates, pick_dt)
			r_query=bisect_left(self.cordinates, drop_dt)

			if r_query == self.n or (r_query < self.n and self.cordinates[r_query]>drop_dt):
				r_query-=1

			if l_query >= self.n or r_query < 0 or l_query>r_query:
				return set()

			res = self.rangeMinQuery(self.sTree, 0, 0, self.n-1, l_query, r_query)


		elif type_q=="stabbing":
			targ_datetime=input("Give datetime:")

			if targ_datetime is None:
				print("Wrong input")
				return set()

			dt=self.fix_query_dt(targ_datetime)
			res, count = self.stabbingQuery(dt)


		else:
			print("Unavailable type of query")

		return res


#------------------------Range Query--------------------------
	def rangeMinQuery(self, tree, index, l_range, r_range, l_query, r_query):
		if r_query < l_query or r_range < l_query or l_range > r_query:
			return set()

		#Query Range inside  of Node's bounds
		if l_query <=l_range and r_range<=r_query:
			return set(tree[index].id)

		mid=l_range+(r_range - l_range)//2

		left_ids=self.rangeMinQuery(tree, 2*index+1, l_range, mid, l_query, r_query)
		right_ids=self.rangeMinQuery(tree, 2*index+2, mid+1, r_range, l_query, r_query)

		return left_ids | right_ids



#------------------------Stabbing Query--------------------------
	def stabbingQuery(self, dt):
		if self.n==0 or not self.sTree:
			print("Empty Tree")
			return set(), 0

		idx=bisect_left(self.cordinates, dt)
		if idx==self.n or (idx <self.n and self.cordinates[idx]>dt):
			idx-=1

		if idx<0:
			return set(),0

		id=set()
		count=0

		l_range = 0
		r_range = self.n - 1
		index = 0

		while l_range <=r_range and index<len(self.sTree):
			node = self.sTree[index]
			id.update(node.id)
			count+=node.lazy

			if l_range == r_range:
				count+=node.val
				break

			mid = l_range + (r_range - l_range)//2

			if idx<=mid:
				r_range=mid
				index = 2*index + 1

			else:
				l_range=mid+1
				index=2*index+2

		return id, count


#------------------------Display-------------------------
	def print_array_tree(self, index: int = 0, l_range: int = 0, r_range: int | None = None, depth: int = 0) -> None:
		if depth == 0:
			print(f"{5 * '-'}Array{5 * '-'}")
			print(self.array)
			print(f"{5 * '-'}SegmentTree{5 * '-'}")
			if self.n == 0 or not self.sTree:
				print("Empty tree")
				return
			r_range = self.n - 1
		
		if r_range is None or l_range > r_range or index >= len(self.sTree):
			return
		
		node = self.sTree[index]
		print(f"{'  ' * depth}[{l_range}..{r_range}] val={node.val}, sum={node.sum}, lazy={node.lazy}, ids={node.id}")
		
		if l_range == r_range:
			return
		
		mid = l_range + (r_range - l_range) // 2
		self.print_array_tree(2 * index + 1, l_range, mid, depth + 1)
		self.print_array_tree(2 * index + 2, mid + 1, r_range, depth + 1)



#------------------------Main--------------------------
if __name__=="__main__":
	segTree=SegmentTree("train.csv")
	segTree.print_array_tree()
	res=segTree.get_query()
	print(f"\n\nResult ids :", res)
