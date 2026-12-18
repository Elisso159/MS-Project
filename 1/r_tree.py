import sys
import time
from datetime import datetime 
from extract_data import DataRetrieval

class Node:
	def __init__(self, flag):
		self.flag=flag 	#flag if a node is a leaf
		self.m= 2
		self.M= 4
		self.node=[]
		self.min_bound_box=None
		self.parent=None

	def update_mbb(self):
		if not self.node:
			self.min_bound_box=None
			return 

		if self.flag:
			#X axis
			x_min=min(b[0] for b in self.node)
			x_max=max(b[1] for b in self.node)

			#Y axis
			y_min=min(b[2] for b in self.node)
			y_max=max(b[3] for b in self.node)

			#Z axis
			z_min=min(b[4] for b in self.node)
			z_max=max(b[5] for b in self.node)

		else:
			box=[child.min_bound_box for child in self.node if child.min_bound_box]

			if not box:
				self.min_bound_box=None
				return

			#X axis
			x_min=min(b[0] for b in box)
			x_max=max(b[1] for b in box)

			#Y axis
			y_min=min(b[2] for b in box)
			y_max=max(b[3] for b in box)

			#Z axis
			z_min=min(b[4] for b in box)
			z_max=max(b[5] for b in box)


		self.min_bound_box=[x_min, x_max, y_min, y_max, z_min, z_max]



class Rtree:
	def __init__(self):
		self.m = 2
		self.M = 4
		self.root = Node(True)
		self.dimension = 3

	def check_intersection(self, b1, b2):
		for i in range(self.dimension):
			min_i=2*i
			max_i=2*i+1
			if b1[max_i] < b2[min_i] or b1[min_i]>b2[max_i]:
				return False
		return True


	def search(self, node, query):
		query_results=[]

		if node.min_bound_box and not self.check_intersection(node.min_bound_box,query):
			return query_results

		if node.flag:
			for item in node.node:
				if self.check_intersection(item, query):
					query_results.append(item)

		else:
			for child in node.node:
				query_results.extend(self.search(child, query))

		return query_results


	def get_enlargement(self, cBox, nBox):
		if not cBox:
			if not nBox:
				return 0 

			new_dx=nBox[1]-nBox[0]
			new_dy=nBox[3]-nBox[2]
			new_dz=nBox[5]-nBox[4]
			new_vol=max(new_dx*new_dy*new_dz,0)

			return new_vol

		cur_dx=cBox[1]-cBox[0]
		cur_dy=cBox[3]-cBox[2]
		cur_dz=cBox[5]-cBox[4]
		cur_vol=max(cur_dx*cur_dy*cur_dz,0)

		new_x_min=min(cBox[0],nBox[0])
		new_x_max=max(cBox[1],nBox[1])

		new_y_min=min(cBox[2],nBox[2])
		new_y_max=max(cBox[3],nBox[3])

		new_z_min=min(cBox[4],nBox[4])
		new_z_max=max(cBox[5],nBox[5])

		new_dx=new_x_max-new_x_min
		new_dy=new_y_max-new_y_min
		new_dz=new_z_max-new_z_min
		new_vol=max(new_dx*new_dy*new_dz,0)

		return new_vol - cur_vol

	#Find the best leaf to place a node
	def choose_leaf(self, mbb , node):
		#Check if the node is a leaf node
		if node.flag:
			return node

		best_child=None
		min_elargement = sys.maxsize

		for n in node.node:
			enlargement = self.get_enlargement(n.min_bound_box, mbb)
			if enlargement < min_elargement:
				min_elargement = enlargement
				best_child = n

		return self.choose_leaf(mbb, best_child)


	def split(self, node):
		items=node.node
		median = len(items)//2 #Split the node in the middle

		n1 = Node(node.flag)
		n1.node=items[:median]
		n1.parent=node.parent
		n1.update_mbb()

		n2=Node(node.flag)
		n2.node=items[median:]
		n2.parent=node.parent
		n2.update_mbb() 

		#It's an inside node, update the parents of the nodes
		if not node.flag:
			for child in n1.node:
				child.parent=n1
			for child in n2.node:
				child.parent=n2

		return n1, n2


	def insert(self, mbb):
		leaf_node=self.choose_leaf(mbb, self.root) #Find the best rectangle
		leaf_node.node.append(mbb)
		leaf_node.update_mbb()

		#Nodes in the rectangle are more than M , then split node
		curr_node = leaf_node
		while len(curr_node.node)>self.M:
			node1, node2 = self.split(curr_node)

			#If its the root 
			if curr_node==self.root:
				new_root = Node(False)
				new_root.node=[node1,node2]
				node1.parent=new_root
				node2.parent=new_root
				new_root.update_mbb()
				self.root=new_root
				break

			#If it's an inside node
			else:
				parent=curr_node.parent
				parent.node.remove(curr_node)
				parent.node.append(node1)
				parent.node.append(node2)
				node1.parent=parent
				node2.parent=parent
				parent.update_mbb()
				curr_node=parent

	def find_leaf(self, node, mbb):
		#If the target node is a leaf
		if node.flag:
			if mbb in node.node:
				return node
			return None

		#Search all the tree
		for child in node.node:
			if child.min_bound_box and self.check_intersection(child.min_bound_box,mbb):
				result=self.find_leaf(child,mbb)

				if result is not None:
					return result

		return None


	def insert_subtree(self,node):
		if node.flag:
			for mbb in node.node:
				self.insert(mbb)

		else:
			for child in node.node:
				self.insert_subtree(child)
			
	#Reconstruction of the tree and forward propagation
	def condenseTree(self, node):
		n=node
		Q=[]

		while n!=self.root:
			parent_node=n.parent
				
			if len(n.node)<self.m:
				parent_node.node.remove(n)
				Q.extend(n.node)

			parent_node.update_mbb()
			n=parent_node

		self.root.update_mbb()

		#Reconstruct 
		for item in Q:
			if isinstance(item,Node):
				self.insert_subtree(item)
			else:
				self.insert(item)



	def delete(self, mbb):
		leaf=self.find_leaf(self.root,mbb)

		if leaf is None:
			print("Leaf not found ")
			return False

		leaf.node.remove(mbb)
		self.condenseTree(leaf)

		#Tree with 1 level 
		while not self.root.flag and len(self.root.node)==1:
			self.root=self.root.node[0]
			self.root.parent=None

		#Empty root
		if not self.root.node:
			self.root=Node(True)

		self.root.update_mbb()

		return True

def get_query():
	print("Insert the spatiotemporal query's data")

	min_long=float(input("Give the minimum longtitude:"))
	max_long=float(input("Give the maximum longtitude:"))

	min_lang=float(input("Give the minimum langtitude:"))
	max_lang=float(input("Give the maximum langtitude:"))


	time1=datetime.strptime(input("Give the left side of the time interval:"), '%Y-%m-%d %H:%M:%S').timestamp()
	time2=datetime.strptime(input("Give the right side of the time interval:"), '%Y-%m-%d %H:%M:%S').timestamp()

	return [min_long, max_long, min_lang, max_lang, time1, time2]




if __name__ == "__main__":

    r_Tree = Rtree()

    dr = DataRetrieval("train.csv")
    subset = dr.df.head(20)

    for row in subset.itertuples(index=False):
        dt = row.pickup_datetime.timestamp()
        lon = row.pickup_longitude
        lat = row.pickup_latitude

        mbb = [lon, lon, lat, lat, dt, dt]
        r_Tree.insert(mbb)

   

