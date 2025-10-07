# import os
# import json

# path = os.path.join(os.path.dirname(__file__), "ds0_Grounded.txt")

# # with open(path, "r") as file:
# #     data = json.load(file)
# file = open("ds0_Groundtruth.dat", "r")


import numpy as np
import math
import matplotlib.pyplot as plt
import scipy
from typing import List, Tuple, Optional
from scipy.linalg import block_diag

# Ground Truth that holds an individual datapoint
class GroundTruthDataPoint:
    def __init__(self, timestamp, x, y , orientation):
        self.timestamp = float(timestamp)
        self.x = float(x)
        self.y = float(y)
        self.orientation = float(orientation)

#Storse a lists of datasets for GroundTruth of datapoints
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


class MeasurementsDataSet:

    def __init__(self, filename):
        self.filename = filename
        self.current_step = None
        self.measurement_pts = []  

    def nextReadTime(self):
        return self.measurement_pts[self.current_step].timestamp

    def __call__(self):
        print("CURR STEP:: ", self.current_step)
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

        self.timestamp = float(timestamp)
        self.barcode_id = int(barcode_id)
        self.range = float(rng)
        self.heading = float(heading)

mmSet = MeasurementsDataSet("ds0_Measurement.dat")
mmSet.read_file() 



class ControlDataPoint:
    def __init__(self, timestamp, v , omega):
        self.timestamp = float(timestamp)
        self.velocity = float(v)
        self.angular_velocity = float(omega)


    
#update this 

class MeasurementsDataPoint:

    def __init__(self, timestamp, barcode_id, rng, heading ):

        self.timestamp = float(timestamp)
        self.barcode_id = int(barcode_id)
        self.range = float(rng)
        self.heading = float(heading)

    def __str__(self):
        return f"timestamp: {self.timestamp}; barcode_id: {self.barcode_id}; range: {self.range}, heading:: {self.heading} "


class MeasurementsDataSet:

    def __init__(self, filename):
        self.filename = filename
        self.current_step = None
        self.measurement_pts = []  

    def nextReadTime(self):

        return float('inf') if self.current_step >= len(self.measurement_pts) else self.measurement_pts[self.current_step].timestamp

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

class ControlDataPoint:
    def __init__(self, timestamp, v , omega):
        self.timestamp = float(timestamp)
        self.velocity = float(v)
        self.angular_velocity = float(omega)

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

class BarcodeMapper:
    def __init__(self, filename):
        self.filename = filename
        self.get_subject = {}

    def __call__(self, key):
        # print("_BARDCODE__CALL::::")
        # print(set(self.get_subject.keys()))
        # print(self.get_subject)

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

class Subject:
    def __init__(self, x, y , x_dev, y_dev):
        self.x = float(x)
        self.y = float(y)
        self.x_dev = float(x_dev)
        self.y_dev = float(y_dev)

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

    def get_subject(self, id: int):
        if id == 2: print("INSIDE SUJECT READER::: ,", id)
        return self.subjects[id]


"""Data Preprocessing"""
gtSet = GroundTruthDataSet("ds0_Groundtruth.dat")
gtSet.read_file()
cSet = ControlDataSet("ds0_Control.dat")
cSet.read_file()

mSet = MeasurementsDataSet("ds0_Measurement.dat")
BMapper = BarcodeMapper("ds0_Barcodes.dat")
mSet.read_file()
BMapper.read_file()
# Measurement = mSet()


# SubjectId = BMapper(int(Measurement.barcode_id))
Reader = SubjectReader("ds0_Landmark_Groundtruth.dat")
Reader.read_file()

# print(Reader.get_subject(SubjectId))



# import pdb
# pdb.set_trace()

# print(mSet.nextReadTime())
import os

# os._exit(1)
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

    first_point = gtSet.data_points[1] 
    x, y, orientation = float(first_point.x), float(first_point.y) , float(first_point.orientation)

    points = [[x,y, orientation]]
    #used as inital starting point so during each look we can have an estimate of dt
    prev = cSet.data_points[0]

    for i in range(1,len(cSet.data_points)):

        #change in time from each data recording
        dt = float(cSet.data_points[i].timestamp) - float(prev.timestamp)

        w, v = float(cSet.data_points[i].angular_velocity),float(cSet.data_points[i].velocity)

        x = x + v*dt*np.cos(orientation)
        y = y + v*dt*np.sin(orientation)

        orientation = orientation + w*dt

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


    n = len(Xarray)

    ax[0].scatter(Xarray[:n], Yarray[:n], color='blue')

    #plot the original starting point so its clear
    ax[0].scatter(Xarray[0], Yarray[0], color='green')

    ax[0].quiver(Xarray[:n], Yarray[:n], Uarray[:n], Varray[:n], 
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

    ax[1].scatter(X_real[:n], Y_real[:n], color='blue')
    ax[1].scatter(X_real[0], Y_real[0], color='green')

    ax[1].quiver(X_real[:n], Y_real[:n], Uarray[:n], Varray[:n], 
        angles='xy', scale_units='xy', scale=2,
        width=0.001, color='red', pivot='tail')

    ax[1].set_aspect('equal')
    ax[1].set_xlabel('X')
    ax[1].set_ylabel('Y')

    ax[1].set_title('Question 3:Real Path')

    # ax.set_xlim([min(Xarray),max(Xarray)])

    plt.show()  

Question_Three()
# import os
# os._exit(1)
"""Question 6"""
def Question_Six():

    print("Question Six: Answer::::::::::::::::::::: \n")
    Reader = SubjectReader("ds0_Landmark_Groundtruth.dat")
    Reader.read_file()

    #The three different start points for the Robot
    part1 = ( 2, 3, 0 )
    part2 = ( 0, 3, 0 )
    part3 = ( 1, -2, 0)




    """Part 1"""

    #get subject 6
    subject6 = Reader.get_subject(6)
    range6 = math.sqrt((part1[0] - float(subject6.x)) ** 2 + (part1[1] - float(subject6.y))**2) 

    #sample from the standard deviation of the subject positions to have a noise factor
    sub6_x_noise = np.random.normal(loc=0.0, scale=float(subject6.x_dev), size=1)[0]
    sub6_y_noise = np.random.normal(loc=0.0, scale=float(subject6.y_dev), size=1)[0]

    #calculate the heading
    heading_direction_change = math.atan2( float(subject6.y) + sub6_y_noise - part1[1] , float(subject6.x) + sub6_x_noise - part1[0]) - part1[2]#* (180.0 / math.pi)

    print(f"at (x, y , theta) | {tuple(part1)} we have a range: {range6} and heading of {heading_direction_change}")


    """Part 2"""
    subject13 = Reader.get_subject(13)
    range13 = math.sqrt((part2[0] - float(subject13.x)) ** 2 + (part2[1] - float(subject13.y))**2) 


    sub13_x_noise = np.random.normal(loc=0.0, scale=float(subject13.x_dev), size=1)[0]
    sub13_y_noise = np.random.normal(loc=0.0, scale=float(subject13.y_dev), size=1)[0]


    heading_direction_change = math.atan2( float(subject13.y) + sub13_y_noise  - part2[1] , float(subject13.x)+ sub13_x_noise - part2[0])  - part2[2] #* (180.0 / math.pi)
    print(f"at (x, y , theta) | {tuple(part2)} we have a range: {range13} and heading of {heading_direction_change}")



    """Part 3"""
    subject17 = Reader.get_subject(17)
    range17 = math.sqrt((part3[0] - float(subject17.x)) ** 2 + (part3[1] - float(subject17.y))**2) 


    sub17_x_noise = np.random.normal(loc=0.0, scale=float(subject17.x_dev), size=1)[0]
    sub17_y_noise = np.random.normal(loc=0.0, scale=float(subject17.y_dev), size=1)[0]

    heading_direction_change = math.atan2( float(subject17.y) + sub17_y_noise - part3[1], float(subject17.x) + sub17_x_noise  - part3[0] )  - part3[2]#* (180.0 / math.pi)
    print(f"at (x, y , theta) | ({tuple(part3)}) we have a range: {range17} and heading of {heading_direction_change}")

Question_Six()
# import os
# os._exit(1)
class AugmentedPoint:
    # def __init__(self, state: List[float], process_noise: List[float], , measurement_noise: List[float]):
    #     self.state 
    def __init__(self, state: np.ndarray, process_noise: np.ndarray, measurement_noise: np.ndarray):
        
        self.augmented_state =np.zeros(3)
        self.augmented_state[:3] = state
        self.Pnoise = process_noise
        self.Mnoise = measurement_noise
class SigmaPoint:
    # def __init__(self, state: List[float], process_noise: List[float], , measurement_noise: List[float]):
    #     self.state 
    def __init__(self, state: np.ndarray, process_noise: np.ndarray, measurement_noise: np.ndarray):
         self.state = state
         self.Pnoise = process_noise
         self.Mnoise = measurement_noise   


    
class UKF:

    def __init__(self, n: int, Wo: float, a_state: AugmentedPoint, S_Cov: np.ndarray):
        self.n = n
        self.Wo = Wo
        self.Wj = (1-Wo) / (2*n)

        #check if distribution works
        self.distribution = np.empty((len(a_state.augmented_state), 2*n+1))
        self.distribution[:, 0] = a_state.augmented_state
        self.reference_a_state = a_state.augmented_state
        self.pnoise = a_state.Pnoise
        self.mnoise = a_state.Mnoise
        self.S = S_Cov

        self.Reader = SubjectReader("ds0_Landmark_Groundtruth.dat")
        self.Reader.read_file()

    def generate_distribution(self):

        coeff = np.sqrt(self.n/(1-self.Wo))
        # print('______')
        # print(self.distribution.shape)

        # print(self.reference_a_state.shape)
        # print(self.S.shape)
        # print('--------')
        for i in range(1, self.n + 1):
            self.distribution[:, i] = self.reference_a_state + coeff*self.S[:,i - 1]

        for j in range(1, self.n + 1):
            self.distribution[:, self.n + j] = self.reference_a_state - coeff*self.S[:,j - 1]

    def _run_motion_model(self, linear: float, angular:float , dt: float) -> List[np.ndarray]:

        datapoints = np.empty(self.distribution.shape)
        # print("_run_motion_model:::    ")
        x, y = self.distribution[0, :], self.distribution[1, :]
        # print(f"shapes (x, thea , x_noise):  {x.shape}, {theta.shape}, {self.pnoise[0, :].shape}")

        print(angular)
        # x += ((linear/angular) if angular else linear) * (np.sin(self.distribution[2, :] + angular*dt) - np.sin(self.distribution[2, :])) + self.pnoise[0,:]
        # y += ((linear/angular) if angular else linear)* (-np.cos(self.distribution[2, :] + angular*dt) + np.cos(self.distribution[2, :])) + self.pnoise[1,:]
        
        theta = self.distribution[2, :] + angular*dt # + self.pnoise[2, :]
        # theta = (theta + np.pi) % (2 * np.pi) - np.pi

        #inspired from: https://stackoverflow.com/questions/4633177/how-to-wrap-a-float-to-the-interval-pi-pi
        theta = (theta + np.pi) % (2*np.pi) - np.pi

        x = x + linear*dt*np.cos(theta) #+ self.pnoise[0,:]
        y = y + linear*dt*np.sin(theta) # + self.pnoise[1,:]

        datapoints[0, :] = x
        datapoints[1, :] = y
        datapoints[2, :] = theta
        
        return datapoints

    def motion_distribution(self, linear: float, angular:float , dt: float) -> Tuple[List[np.ndarray], np.ndarray]:
        
        new_distribution = np.empty((self.distribution.shape))

        datapoints = self._run_motion_model(linear, angular, dt)
        x_f = self.Wo*datapoints[:, 0]
        
        # print(datapoints.shape)
        # print(x_f.shape)

        x_f += np.sum(self.Wj*datapoints[:, 1:], axis=1)
        # print(x_f.shape)

        return datapoints, x_f

    def get_Pf(self, moved_pts:np.ndarray, xf:np.ndarray, Q: np.ndarray) -> np.ndarray:
            coeff = self.Wj
            # print("GET PF")
            difference_in_X = moved_pts - xf[:, np.newaxis]
            difference_in_X[2, :] = (difference_in_X[2, :] + np.pi) % (2*np.pi) - np.pi 

            # print(difference_in_X.shape)



            diff_times_weights = np.empty(difference_in_X.shape)
            diff_times_weights[:, 0] = difference_in_X[:, 0] * self.Wo
            diff_times_weights[:, 1:] = difference_in_X[:, 1:] * self.Wj

            squared_vals = (diff_times_weights)@ difference_in_X.T
            # print(squared_vals.shape)


        
            return Q + squared_vals

    def get_Pz(self, moved_measurements:np.ndarray, zf:np.ndarray, R: np.ndarray) -> np.ndarray:
            coeff = self.Wj
            # print("GET PF")
            difference_in_Z = moved_measurements - zf[:, np.newaxis]
            difference_in_Z[1, :] = (difference_in_Z[1, :] + np.pi) % (2*np.pi) - np.pi

            diff_times_weights = np.empty(difference_in_Z.shape)
            diff_times_weights[:, 0] = difference_in_Z[:, 0] * self.Wo
            diff_times_weights[:, 1:] = difference_in_Z[:, 1:] * self.Wj
            squared_vals = (diff_times_weights)@ difference_in_Z.T
            # print(squared_vals.shape)



            return R + squared_vals

    def get_measurements(self, xs: np.ndarray, id: int, xf: np.ndarray):
            subject13 = self.Reader.get_subject(id)
            # import pdb
            # pdb.set_trace()
            range13s = np.sqrt((xs[0, :] - float(subject13.x)) ** 2 + (xs[1, :] - float(subject13.y))**2) 

            # sub13_x_noise = np.random.normal(loc=0.0, scale=float(subject13.x_dev), size=1)[0]
            # sub13_y_noise = np.random.normal(loc=0.0, scale=float(subject13.y_dev), size=1)[0]

            heading_direction_changes = np.arctan2(float(subject13.y)  - xs[1,:], float(subject13.x) - xs[0,:]) - xf[2]

            return np.array([range13s, heading_direction_changes])

    def get_Covariance(self, xs: np.ndarray, xf: np.ndarray,  R: np.ndarray, Id: int ) -> Tuple[np.ndarray]:

        zs = self.get_measurements(xs , Id, xf)
        # print("GET_COV")
        # print(xs.shape, xf.shape)
        x_diffs = xs - xf[:, np.newaxis]

        # print("X_Diffs: ", x_diffs.shape)
        # z_diffs = zs - zf

        z_f = self.Wo*zs[:, 0]
        z_f += np.sum(self.Wj*zs[:, 1:], axis=1)
        Pz = self.get_Pz(zs, z_f, R)

        difference_in_Z = zs - z_f[:, np.newaxis]
        difference_in_Z[1, :] = (difference_in_Z[1, :] + np.pi) % (2*np.pi) - np.pi

        difference_in_X = xs - xf[:, np.newaxis]
        difference_in_X[2, :] = (difference_in_X[2, :] + np.pi) % (2*np.pi) - np.pi  

        diff_times_weights = np.empty(difference_in_X.shape)
        diff_times_weights[:, 0] = difference_in_X[:, 0] * self.Wo
        diff_times_weights[:, 1:] = difference_in_X[:, 1:] * self.Wj

        return Pz, diff_times_weights @ difference_in_Z.T, z_f


    def final_update(self,xs: np.ndarray, xf: np.ndarray,Pf:np.ndarray, R: np.ndarray , sensor_read_exists: bool = False):

        if not sensor_read_exists:
                return xf, Pf

        Measurement = mSet()
        print(type(Measurement.barcode_id))
        SubjectId = BMapper(Measurement.barcode_id)
        if SubjectId not in self.Reader.subjects:
            print("HEREE:: ", SubjectId)

            return xf, Pf


        CovZ, CovXZ,zf = self.get_Covariance(xs, xf, R, SubjectId)
        # CovZ = 0.5*(CovZ + CovZ.T)

        # CovZ += 1e-5*np.eye(CovZ.shape[0])
        Kf = CovXZ @ np.linalg.solve(CovZ, np.eye(CovZ.shape[0]))
        
        zk = np.array([Measurement.range, Measurement.heading])

        diff = zk - zf
        diff[1] = (diff[1] + np.pi) % (2*np.pi) - np.pi


        xa = xf + Kf@(diff) 
        P = Pf - Kf @ CovZ @ Kf.T 
        # P = 0.5*(P + P.T)

        return xa, P

    # def get_Sf(self, moved_pts:np.ndarray, xf:np.ndarray, Q: np.ndarray) -> np.ndarray:

    #     coeff = np.sqrt(self.Wj)
    #     print('\n\n')
    #     print("self.get_Sf:::::")
    #     print("MOVED PTSS SHAPE: ", moved_pts.shape)
    #     print("SHAPE OF XF: , ", xf.shape)
    #     difference_in_X = moved_pts[:, 1:] - xf[:, np.newaxis]
    #     print("DFF IN X: ", difference_in_X.shape)

    #     cols = coeff*difference_in_X

    #     sqrt_Q = np.linalg.cholesky(Q)
    #     print("shape of cols: ", cols.shape)
    #     qr_matrix = np.hstack([cols, sqrt_Q])

    #     print("SHAPE OF QR: ", qr_matrix.shape)

    #     _, R = np.linalg.qr(qr_matrix.T, mode='reduced')

    #     Sf = R.T
    #     difference_in_X0 = moved_pts[:, 0] - xf[:, np.newaxis]

    #     S_updated = cholesky_update(Sf, difference_in_X0, alpha=np.sign(W0)*np.sqrt(abs(W0)))

    #     return S_updated    

    # def get_Sfz(moved_pts, xf, R):


    #     measurements = __measurement_model(values)


    #     #update to be Wo and Wj
    #     coeffs = np.sqrt(self.Wo)

    #     zf = np.sum(coeffs*measurements)


    #     difference_in_X = measurements[:1] - zf

    #     #double check this 
    #     cols = coeff*difference_in_X

    #     qr_matrix = np.hstack([weighted_devs, np.linalg.cholesky(Q)])

    #     _, R = np.linalg.qr(qr_matrix.T, mode='reduced')

    #     Sf = R.T
    #     difference_in_X0 = moved_pts[0] - xf
    #     S_updated = cholesky_update(Sf, difference_in_X0, alpha=np.sign(W0)*np.sqrt(abs(W0)))


    #     return measurements, zf, Sz_updated



# class UKF:
#     __init__()
os._exit(1)
def Question_Seven():
    P = []
    n, Wo = 3, .2 #previous at .5
    
    first_point = gtSet.data_points[1] 
    mean = np.array([float(first_point.x), float(first_point.y) , float(first_point.orientation)])
    # initalizes from the ground truth reading

    # A = np.random.randn((n,n))
    # P = A*A.T

    ## initail guess there is no correlation between "error in any reading"
    S = np.eye(3)
    P = S @ S.T

    Q = [
        [0.015, 0 , 0],
        [0, 0.015, 0],
        [0, 0, 0.005]
        # [0.0001, 1e-10 , 1e-7],
        # [1e-10, 0.0001, 1e-7],
        # [1e-7, 1e-7, 0.003]
    ]
    # Q = np.random.randn(3,3)
  
    # Q = Q @ Q.T
    R = [
        [0.01, 0],
        [0, 0.01]
    ]

    most_recent_sub_id = float('inf')

    # measurement_noise =  np.random.normal(loc=0.0, scale=float(subject6.y_dev), size=1)[0]
    Qu = np.diag([5e-3, 1e-2])

    first_point = gtSet.data_points[1] 
    x, y, theta = float(first_point.x), float(first_point.y) , float(first_point.orientation)
    


    points = [[x, y, theta]]

    #used as inital starting point so during each look we can have an estimate of dt
    prev = cSet.data_points[0]
    Q = np.array(Q)
    R =  np.array(R)

    for i in range(1,len(cSet.data_points)):

        #change in time from each data recording
        dt = float(cSet.data_points[i].timestamp) - float(prev.timestamp)
        # print("Dt: ", dt)

        angular, linear = float(cSet.data_points[i].angular_velocity),float(cSet.data_points[i].velocity)

        # Jx = [
        #         [1, 0 , -linear*dt*np.sin(theta+angular*dt)],
        #         [1, 0 , linear*dt*np.cos(theta+angular*dt)],
        #         [0,  0,   1]
        # ]

        Ju = [
                [dt*np.cos(theta+angular*dt), -linear*dt**2*np.cos(theta+angular*dt)],
                [dt*np.sin(theta+angular*dt),  linear*dt**2*np.cos(theta+angular*dt)],
                [0,  dt]
        ]

        Ju = np.array(Ju)


        v = np.random.multivariate_normal(mean=np.zeros(R.shape[0]), cov=R, size=1)
        w = np.random.multivariate_normal(mean=np.zeros(Q.shape[0]), cov=Q, size=7)


        x_aug = AugmentedPoint(mean, w.T, v)
        P_aug = block_diag(P, Q, R)
        # print(P_aug.shape)
        # S_aug = np.linalg.cholesky(P_aug)
        #https://numpy.org/doc/2.3/reference/generated/numpy.linalg.cholesky.html
        S = np.linalg.cholesky(P)
        pts = UKF(n=3, Wo=Wo, a_state=x_aug, S_Cov=S)
        

        pts.generate_distribution()
        moved_spts, x_f = pts.motion_distribution(linear, angular , dt)

        Pf = pts.get_Pf(moved_spts, x_f, Q)
        # z = pts.get_measurements(moved_spts)
        # Pz, Pxz = pts.get_Covariance(moved_spts, x_f, R)


        useSensor =  mSet.nextReadTime() < cSet.data_points[i].timestamp
        mean, P = pts.final_update(moved_spts, x_f, Pf, R, sensor_read_exists=useSensor)


        Q = Ju @ Qu @ Ju.T

        print(P)
        if np.isnan(P).any():
            print("Nan at run:: ", i)
            break

        points.append(mean)
        prev = cSet.data_points[i]
        if i  == 20: break

    n = -1
    Xarray= np.array([p[0] for p in points[:n]])

    Yarray = np.array([p[1] for p in points[:n]])
    Oarray = np.array([p[2] for p in points[:n]])

    #had to make the unit vector smaller here but was still to large
    Uarray = 0.01*np.cos(Oarray)
    Varray =  0.01*np.sin(Oarray)

    fig, ax = plt.subplots(1, 2)

    ax[0].scatter(Xarray, Yarray, color='blue')

    #plot the original starting point so its clear
    ax[0].scatter(Xarray[0], Yarray[0], color='green')

    # ax[0].quiver(Xarray, Yarray, Uarray, Varray, 
    #     angles='xy', scale_units='xy', scale=2,
    #     width=0.008, color='red', pivot='tail')

    
    x_lower = min(min(Xarray)*1.15, min(Xarray)*0.95)
    x_max = max(max(Xarray)*1.15, max(Xarray)*0.95)    
    y_lower = min(min(Yarray)*1.15, min(Yarray)*0.95)
    y_max = max(max(Yarray)*1.15 ,max(Yarray)*0.95)
    # ax[0].set_xlim([x_lower, x_max])
    # ax[0].set_ylim([y_lower, y_max])
    ax[0].set_aspect('equal')
    ax[0].set_xlabel('X')
    ax[0].set_ylabel('Y')

    ax[0].set_title('Question 7: Estimated Path')

    ### Real Path from the Ground truth reading
    X_real = [float(gt.x) for gt in gtSet.data_points[:n]]
    Y_real = [float(gt.y) for gt in gtSet.data_points[:n]]
    O_real = [float(gt.orientation) for gt in gtSet.data_points[:n]]

    Uarray = 0.005*np.cos(O_real)
    Varray =  0.005*np.sin(O_real)

    ax[1].scatter(X_real, Y_real, color='blue')
    ax[1].scatter(X_real[0], Y_real[0], color='green')

    # ax[1].quiver(X_real, Y_real, Uarray, Varray, 
    #     angles='xy', scale_units='xy', scale=1,
    #     width=0.01, color='red', pivot='tail')

    ax[1].set_aspect('equal')
    ax[1].set_xlabel('X')
    ax[1].set_ylabel('Y')

    ax[1].set_title('Question 7:Real Path')

    # ax.set_xlim([min(Xarray),max(Xarray)])

    plt.show()  
    #update Q

    #     make_Sr(moved_spts, xf, Q)

    
Question_Seven()
    

#Q modeling Ideas:


#https://slab.sites.stanford.edu/sites/g/files/sbiybj25201/files/media/file/stacey_sfm_2021_0.pdf
#https://www.cs.rpi.edu/academics/courses/spring06/ira/handouts/assign2.pdf
#https://www.reddit.com/r/ControlTheory/comments/10e21mp/how_do_you_estimate_tbe_process_noise_of_a_kalman/
#https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/10-Unscented-Kalman-Filter.ipynb


# for p in points:
#     print(p)
##https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.quiver.html?utm_source=chatgpt.com
## https://www.geeksforgeeks.org/python/quiver-plot-in-matplotlib/
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html
# https://docs.python.org/3/library/math.html
##https://www.geeksforgeeks.org/python/reading-dat-file-in-python/
#https://stackoverflow.com/questions/51515423/generate-sample-data-with-an-exact-mean-and-standard-deviation
#https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.block_diag.html?utm_source=chatgpt.com
#https://numpy.org/doc/2.1/reference/random/generated/numpy.random.multivariate_normal.html?utm_source=chatgpt.com