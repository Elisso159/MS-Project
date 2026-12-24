import time
import matplotlib.pyplot as plt
import pandas as pd
from Line_Intersections import sweep_line,bf_n_segm_intersection
from Segment import LineSegment,Point
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from preprocess import format2_timestamp, remov_non_valid_trips


bf_operations = 0
sw_operations = 0

def create_segments(points: pd.DataFrame, subset_n: int) -> list[LineSegment]:
    """pseudo random smapling (random state=42 ) and create segments""" 
    samples = points.sample(n=subset_n, random_state=42)
    segments= []
    for idx,row in samples.iterrows():
        segments.append(LineSegment(Point(row.pickup_longitude , row.pickup_latitude) , Point(row.dropoff_longitude , row.dropoff_latitude), id=idx))
    return segments

def plot_res(ax,x , y , n,inter , * , type : int ):
    ax.scatter(x , y)
    ax.set_title(f"|Subset| = {n}) Brute Force |Intersections| = {inter}" if type ==1 else f"|Subset| = {n} Sweep Line |Intersections| = {inter}")
    ax.set_ylabel("y")
    ax.set_xlabel("x")

def compare(points: pd.DataFrame, n: list[int]) -> None:
    bf_time = []
    sw_time = []
    intersection_p =[]
    bf_operations = []
    sw_operations = []
    sw_intersection_p = []
    threashold = 200

    n_ax = list(filter(lambda i :  i <threashold ,n))
    print(len(n_ax))

    _, ax = plt.subplots(ncols= 2, nrows=len(n_ax) , figsize=(18,10))

    for idx,i in enumerate(n):
        segments = create_segments(points, i)
        t0 = time.perf_counter()
        bf_pts,_,oper = bf_n_segm_intersection(segments)
        t_bf = time.perf_counter() - t0
        bf_operations.append(oper)
        bf_time.append(t_bf)
        intersection_p.append(len(bf_pts))

        t0 = time.perf_counter()
        sw_pts,_,oper = sweep_line(segments)
        t_sw = time.perf_counter() - t0
        sw_intersection_p.append(len(sw_pts))
        sw_operations.append(oper)
        sw_time.append(t_sw)

        print("bf points " , len(bf_pts))
        print("sweep line points " , len(sw_pts))

        if i < threashold : 
            plot_res(ax[idx , 0] , [p.x for p in bf_pts] , [p.y for p in bf_pts] , i ,len(bf_pts), type=1)
            plot_res(ax[idx , 1] , [p.x for p in sw_pts] , [p.y for p in sw_pts] , i,len(sw_pts) , type=2 )

    plt.tight_layout()
    plt.show()

    _,ax = plt.subplots(ncols=2 , nrows=1 , figsize=(10,8))

    # time comparison between brute force and sweep line
    ax[0].plot(n,bf_time , marker="o")
    ax[0].plot(n,sw_time , marker="o")
    ax[0].set_title("Time Comparison")
    ax[0].set_xlabel("|Segment Subset (n)|")
    ax[0].set_ylabel("Running Time")
    ax[0].legend(["Brute Force","Sweep Line"])

    # Comparison between brute force intersection checks (n^2) and sweep line 
    ax[1].plot(n,bf_operations , marker="x")
    ax[1].plot(n , sw_operations , marker="x")
    ax[1].set_title("|Subset| / Intersection Check Operations Comparison")
    ax[1].set_ylabel("|Intersection Check Operations|")
    ax[1].set_xlabel("|Line Subset (n)|")
    ax[1].legend(["Brute Force","Sweep Line"])

    plt.tight_layout()
    plt.show()
 
if __name__ == "__main__":
    datetime_col = ["pickup_datetime", "dropoff_datetime"]
    df = pd.read_csv("train.csv", keep_default_na=False)
    df = format2_timestamp(df, datetime_col)
    df = remov_non_valid_trips(df, ["passenger_count", "trip_duration"])
    compare(df, [10, 30, 50, 70, 100, 150, 200 , 250 , 300 , 350 , 400 , 450 , 500 , 550 , 600 , 650 , 700])


