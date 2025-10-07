# import os
# import json

# path = os.path.join(os.path.dirname(__file__), "ds0_Grounded.txt")

# # with open(path, "r") as file:
# #     data = json.load(file)
# file = open("ds0_Groundtruth.dat", "r")

import numpy
import numpy as np
import math
import matplotlib.pyplot as plt


class GroundTruthDataPoint:
    def __init__(self, timestamp, x, y , orientation):
        self.timestamp = timestamp
        self.x = x
        self.y = y
        self.orientation = orientation

class GroundTruthDataSet:
    def __init__(self, filename):
        self.filename = filename
        self.data_points = []

    def read_file(self):
        file = open(self.filename, "r")

        for line in file:
            if line.startswith('#'):
                continue
            line = line.split()
            self.data_points.append(GroundTruthDataPoint(*line))

class ControlDataPoint:
    def __init__(self, timestamp, v , omega):
        self.timestamp = timestamp
        self.velocity = v
        self.angular_velocity = omega

class ControlDataSet:
    def __init__(self, filename):
        self.filename = filename
        self.data_points = []   

    def read_file(self):
        file = open(self.filename, "r")

        for line in file:
            if line.startswith('#'):
                continue
            line = line.split()
            self.data_points.append(ControlDataPoint(*line))

# update this too
class Barcode_Mapper:
    def __init__(self, filename):
        self.filename = filename
        self.get_subject = {}

    def __call__(self, key):
        return self.get_subject[key]

    def __str__(self):
        return f"{self.get_subject}"
    def read_file(self):
        file = open(self.filename, "r")

        for line in file:
            if line.startswith('#'):
                continue

            line = line.split()

            if not line: continue     
            # Store each subject with its key as the subject ID

            self.get_subject[int(line[1])] = int(line[0])

# bm = Barcode_Mapper(filename='ds0_BarCodes.dat')
# bm.read_file()

# print(bm)
# import os
# os._exit(0)
class Subject:
    def __init__(self, x, y , x_dev, y_dev):
        self.x = x
        self.y = y
        self.x_dev = x_dev
        self.y_dev = y_dev

class SubjectReader:
    def __init__(self, filename):
        self.filename = filename
        self.subjects = {}   

    def read_file(self):
        file = open(self.filename, "r")

        for line in file:
            if line.startswith('#'):
                continue

            line = line.split()

            # Store each subject with its key as the subject ID
            self.subjects[int(line[0])] = Subject(*line[1:])

    def get_subject(self, id):
        return self.subjects[id]

class MeasurementsDataSet:

    def __init__(self, filename):
        self.filename = filename
        self.current_step = None
        self.measurement_pts = []  

    def nextReadTime(self):
        return self.measurement_pts[self.current_step].timestamp

    def __call__(self):
        self.current_step += 1
        return self.measurement_pts[self.current_step - 1]

    def read_file(self):

        self.current_step = 0
        file = open(self.filename, "r")
        for line in file:
            if line.startswith('#'):
                continue
            line = line.split()
            self.measurement_pts.append(MeasurementsDataPoint(*line))

class MeasurementsDataPoint:

    def __init__(self, timestamp, barcode_id, rng, heading ):

        self.timestamp = timestamp
        self.barcode_id = barcode_id
        self.range = rng
        self.heading = heading

mmSet = MeasurementsDataSet("ds0_Measurement.dat")
mmSet.read_file() 

print(mmSet())
import os
os._exit(0)

"""Data Preprocessing"""
gtSet = GroundTruthDataSet("ds0_Groundtruth.dat")
gtSet.read_file()
cSet = ControlDataSet("ds0_Control.dat")
cSet.read_file()

# import pdb
# pdb.set_trace()


""" Solution to Question 2"""
def Question_Two():

    # We start with the first position of the ground Truth trajecrtory to gather estimations
    first_point = gtSet.data_points[0] 
    x, y, orientation = float(first_point.x), float(first_point.y) , float(first_point.orientation)


    #speeds for the question (linear, angular, time)
    list_of_speeds = [[0.5, 0 , 1], [0, -1/(2*np.pi), 1],  [0.5, 0, 1],  [0, 1/(2*np.pi), 1],  [0.5, 0, 1]]


    #first of the points
    points = [[x,y, orientation]]

    # Updatse
    for v, w, dt in list_of_speeds:
        orientation = orientation + w*dt
        x = x + v*dt*np.cos(orientation)
        y = y + v*dt*np.sin(orientation)
        points.append((x, y, orientation))


    #realized that for plotting storing a list of points wasn't the most effective
    Xarray= np.array([p[0] for p in points])
    Yarray = np.array([p[1] for p in points])
    Oarray = np.array([p[2] for p in points])

    #used as unit vectors to display the direction of the robot at each point
    Uarray = 0.2*np.cos(Oarray)
    Varray = 0.2*np.sin(Oarray)

    fig, ax = plt.subplots()


    #plots each point
    ax.scatter(Xarray, Yarray, color='blue')

    #plots each unit vector
    ax.quiver(Xarray, Yarray, Uarray, Varray, 
        angles='xy', scale_units='xy', scale=1,
        width=0.005, color='red', pivot='tail')

    ax.set_aspect('equal')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')

    ax.set_xlim([-0.5,1.5])
    ax.set_ylim([1.6,2.7])
    ax.set_title('Question 2')
    plt.show()


Question_Two()

""" Solution to Question 3"""
def Question_Three():

    x, y, orientation = float(first_point.x), float(first_point.y) , float(first_point.orientation)

    points = [[x,y, orientation]]
    #used as inital starting point so during each look we can have an estimate of dt
    prev = cSet.data_points[0]

    for i in range(1,len(cSet.data_points)):

        #change in time from each data recording
        dt = float(cSet.data_points[i].timestamp) - float(prev.timestamp)

        w, v = float(cSet.data_points[i].angular_velocity),float(cSet.data_points[i].velocity)

        orientation = orientation + w*dt
        x = x + v*dt*np.cos(orientation)
        y = y + v*dt*np.sin(orientation)

        points.append((x, y, orientation))

        #set the new previous time step
        prev = cSet.data_points[i]

    Xarray= np.array([p[0] for p in points])
    Yarray = np.array([p[1] for p in points])
    Oarray = np.array([p[2] for p in points])

    #had to make the unit vector smaller here but was still to large
    Uarray = 0.1*np.cos(Oarray)
    Varray =  0.1*np.sin(Oarray)

    fig, ax = plt.subplots(1, 2)




    ax[0].scatter(Xarray, Yarray, color='blue')

    #plot the original starting point so its clear
    ax[0].scatter(Xarray[0], Yarray[0], color='green')

    ax[0].quiver(Xarray, Yarray, Uarray, Varray, 
        angles='xy', scale_units='xy', scale=2,
        width=0.001, color='red', pivot='tail')

    ax[0].set_aspect('equal')
    ax[0].set_xlabel('X')
    ax[0].set_ylabel('Y')

    ax[0].set_title('Question 3: Estimated Path')

    ### Real Path from the Ground truth reading
    X_real = [float(gt.x) for gt in gtSet.data_points]
    Y_real = [float(gt.y) for gt in gtSet.data_points]
    O_real = [float(gt.orientation) for gt in gtSet.data_points]

    Uarray = 0.1*np.cos(O_real)
    Varray =  0.1*np.sin(O_real)

    ax[1].scatter(X_real, Y_real, color='blue')
    ax[1].scatter(X_real[0], Y_real[0], color='green')

    ax[1].quiver(X_real, Y_real, Uarray, Varray, 
        angles='xy', scale_units='xy', scale=2,
        width=0.001, color='red', pivot='tail')

    ax[1].set_aspect('equal')
    ax[1].set_xlabel('X')
    ax[1].set_ylabel('Y')

    ax[1].set_title('Question 3:Real Path')

    # ax.set_xlim([min(Xarray),max(Xarray)])

    plt.show()  

Question_Three()

"""Question 6"""
def Question_Six():

    print("Question Six: Answer::::::::::::::::::::: \n\n")
    Reader = SubjectReader("ds0_Landmark_Groundtruth.dat")
    Reader.read_file()

    #The three different start points for the Robot
    part1 = ( 2, 3, 0 )
    part2 = ( 0, 3, 0 )
    part3 = ( 1, -2, 0)

    """Part 1"""

    #get subject 6
    subject6 = Reader.get_subject(6)
    range6 = math.sqrt((part1[0] - float(subject6.x)) ** 2 + (part1[1] - float(subject6.y))) 

    #sample from the standard deviation of the subject positions to have a noise factor
    sub6_x_noise = np.random.normal(loc=0.0, scale=float(subject6.x_dev), size=1)[0]
    sub6_y_noise = np.random.normal(loc=0.0, scale=float(subject6.y_dev), size=1)[0]

    #calculate the heading
    heading_direction_change = math.atan2(float(subject6.x) + sub6_x_noise - part1[0], float(subject6.y) + sub6_y_noise - part1[1] ) * (180.0 / math.pi)

    print(f"at (x, y , theta) | {tuple(part1)} we have a range: {range6} and heading of {heading_direction_change}")


    """Part 2"""
    subject13 = Reader.get_subject(13)
    range13 = math.sqrt((part2[0] - float(subject13.x)) ** 2 + (part2[1] - float(subject13.y))) 


    sub13_x_noise = np.random.normal(loc=0.0, scale=float(subject13.x_dev), size=1)[0]
    sub13_y_noise = np.random.normal(loc=0.0, scale=float(subject13.y_dev), size=1)[0]


    heading_direction_change = math.atan2(float(subject13.x)+ sub13_x_noise - part2[0], float(subject13.y) + sub13_y_noise  - part2[1] ) * (180.0 / math.pi)
    print(f"at (x, y , theta) | {tuple(part2)} we have a range: {range13} and heading of {heading_direction_change}")



    """Part 3"""
    subject17 = Reader.get_subject(17)
    range17 = math.sqrt((part3[0] - float(subject17.x)) ** 2 + (part3[1] - float(subject17.y))) 

    sub17_x_noise = np.random.normal(loc=0.0, scale=float(subject17.x_dev), size=1)[0]
    sub17_y_noise = np.random.normal(loc=0.0, scale=float(subject17.y_dev), size=1)[0]

    heading_direction_change = math.atan2(float(subject17.x) + sub17_x_noise  - part3[0], float(subject17.y) + sub17_y_noise - part3[1] ) * (180.0 / math.pi)
    print(f"at (x, y , theta) | ({tuple(part3)}) we have a range: {range17} and heading of {heading_direction_change}")

Question_Six()
# for p in points:
#     print(p)
##https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.quiver.html?utm_source=chatgpt.com
## https://www.geeksforgeeks.org/python/quiver-plot-in-matplotlib/
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html
# https://docs.python.org/3/library/math.html
##https://www.geeksforgeeks.org/python/reading-dat-file-in-python/
#https://stackoverflow.com/questions/51515423/generate-sample-data-with-an-exact-mean-and-standard-deviation


