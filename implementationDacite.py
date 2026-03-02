from dataclasses import dataclass, field
from dacite import from_dict
from typing import List, Optional
import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

"""
Attributes:
    FILE_TAG (str): the indicator of the type of file being used, .json for this fio output
    IMAGE_TAG (str): the indicator of the type of image to be oututted
    FIGDPI (int): the dpi of the outputted image
    JOB_READ (str): how the test file (in the job section) labels that it is testing read functionality
    JOB_WRITE (str): how the test file (in the job section) labels that it is testing write functionality
    READ_TITLE (str): the key name of the read section
    WRITE_TITLE (str): the key name of the write section
    JOB_KEY (str): the key name of the jobs section
    BS_KEY (str): the key name of the bytesize data
    CLAT_KEY (str): the key name of the completion latency section
    PERCENT_KEY (str): the key name of the percentile data
    BIN_KEY (str): the key name for the histogram bins of the CLAT section
    MEAN_KEY (str): the key name for mean data
    MIN_KEY (str): the key name fo min data
    MAX_KEY (str): the key name for max data
    STD_KEY (str): the key name for standard deviation data
    DISK_KEY (str): the key name for the disk section
    NAME_KEY (str): the key name for the device name data in the disk section
    FVERSION_KEY (str): the key name for the fio version data
    JOBOP_KEY (str): the key name for the job options section in the jobs section
    RW_KEY (str): the key name for the test type (read or write) data in the job options section
    LAT_KEY (str): the key name for the latency section
    LATNS_KEY (str): the key name for the nanosecond latency data
    LATUS_KEY (str): the key name for microsecond latency data
    LATMS_KEY (str): the key name for millisecond latency data
    BW_KEY (str): the key name for the bandwidth (gives mean bandwidth)
    BWMIN_KEY (str): the key name for bandwidth min data (unique naming style from standard)
    BWMAX_KEY (str): the key name for bandwidth max data
    BWDEV_KEY (str): the key name for bandwidth standard deviation data
    IOPS_KEY (str): the key name for the input output per second (gives mean iops)
    IOPSMIN_KEY (str): the key name for iops min data
    IOPSMAX_KEY (str): the key name for iops max data
    IOPSDEV_KEY (str): the key name for iops standard deviation data
    CLATP_X (str): the x axis label for CLATP graphs
    CLATP_Y (str): the y axis label for CLATP graphs
    CLATP_TITLE (str): the title portion for CLATP graphs added after device/job-type
    LATP_X (str): the x axis label for LATP graphs
    LATP_Y (str): the y axis label for LATP graphs
    LATP_TITLE (str): the title portion for LATP graphs graphs added after device/job-type
    CLATH_X (str): the x axis label for CLATH graphs
    CLATH_Y (str): the y axis label for CLATH graphs
    CLATH_TITLE (str): the title portion for CLATH graphs added after device/job-type
    BW_X (str): the x axis label for BW graphs
    BW_Y (str): the y axis label for BW graphs
    BW_TITLE (str): the title portion for BW graphs added after device/job-type
    IOPS_X (str): the x axis label for IOPS graphs
    IOPS_Y (str): the y axis label for IOPS graphs
    IOPS_TITLE (str): the title portion for IOPS graphs added after device/job-type
    FIGWIDTH (int): width of the figure
    FIGHEIGHT (int): height of the figure
    PAD (int): padding of the bar labels, dictates how far from the bars they are
    FSIZE: (int): font size for bar labels
    BASE_STYLE (str): baseclass graphing style, line by default
    CLATP_STYLE (str): CLATP graphing style, line by default
    LATP_STYLE (str): LATP graphing style, bar by default
    CLATH_STYLE (str): CLATH graphing style, area by default
    BW_STYLE (str): BW graphing style, errorbar by default
    IOPS_STYLE (str): IOPS graphing style, errorbar by default
    FILTER1 (str): first filter constraint for determining valid jsons
    FILTER2 (str): second filter constraint for determining valid jsons
    OUTLIER_CO (int): coefficient for the number of standard deviations away from the mean determines outliers


"""

FILE_TAG = ".json"
IMAGE_TAG = ".png"
FIGDPI = 200
JOB_READ = "randread"
JOB_WRITE = "randwrite"
READ_TITLE = "read"
WRITE_TITLE = "write"

JOB_KEY = "jobs"
BS_KEY = "bs"
CLAT_KEY = "clat_ns"
PERCENT_KEY = "percentile"
BIN_KEY = "bins"
MEAN_KEY = "mean"
MIN_KEY = "min"
MAX_KEY = "max"
STD_KEY = "stddev"
DISK_KEY = "disk_util"
NAME_KEY = "name"
FVERSION_KEY = "fio version"
JOBOP_KEY = "job options"
RW_KEY = "rw"
LAT_KEY = "lat_ns"
LATNS_KEY = "latency_ns"
LATUS_KEY = "latency_us"
LATMS_KEY = "latency_ms"
BW_KEY = "bw"
BWMIN_KEY = "bw_min"
BWMAX_KEY = "bw_max"
BWDEV_KEY = "bw_dev"
IOPS_KEY = "iops"
IOPSMIN_KEY = "iops_min"
IOPSMAX_KEY = "iops_max"
IOPSDEV_KEY = "iops_stddev"

CLATP_X = PERCENT_KEY
CLATP_Y = CLAT_KEY
CLATP_TITLE = " Percentile Clat Measurements"
LATP_X = "latency bins"
LATP_Y = "percentage of latency measurements"
LATP_TITLE = " Percentage Latency Histogram"
CLATH_X = "completion latency (ns)"
CLATH_Y = "frequency"
CLATH_TITLE = " Clat Frequencies (outliers filtered)"
BW_X = "Bandwidth Errorbar"
BW_Y = "Bandwidth Measurement (Kbytes per second)"
BW_TITLE = " Average and Range of Bandwidth"
IOPS_X = "IOPS Errorbar"
IOPS_Y = "IOPS Measurement"
IOPS_TITLE = " Average and Range of IOPS (input and output per sec)"
FIGWIDTH = 9
FIGHEIGHT = 6
PAD = 3
FSIZE = 5
BASE_STYLE = "line"
CLATP_STYLE = "line"
LATP_STYLE = "bar"
CLATH_STYLE = "area"
BW_STYLE = "errorbar"
IOPS_STYLE = "errorbar"

FILTER1 = FVERSION_KEY
FILTER2 = JOB_KEY
OUTLIER_CO = 3



def loadJsons ():
    """module function used to move and convert the jsons within the directory into a list of dicts. Filtering occurs here.

    Returns:
        jsons (list): list of filtered jsons converted to dicts 
    """
    jsons = []
    directory = os.path.dirname(os.path.abspath(__file__))
    for file in os.listdir(directory):
        if file.endswith(FILE_TAG):
            with open(os.path.join(directory, file), 'r') as f:
                j = json.load(f)
                if FILTER1 in j and FILTER2 in j:
                    jsons.append(j)
    return jsons

@dataclass
class InData:
    """lowest dataclass level of fio dict information"""
    min: Optional[float] #: min: variable for min data vals
    max: Optional[float] #: max: variable for max data vals
    mean: Optional[float] #: mean: variable for mean data vals
    stddev: Optional[float] #: stddev: variable for standard deviation data vals
    percentile: Optional[dict] #: percentile: dict holding percentile information for graphing
    bins: Optional[dict] #: bins: dict holding histogram bin information for graphing

    def get(self, key, default):
        """overload of get to mimic safe access of attributes (might be boiler plate)

        Args:
            key (str): key name for attributes within dataclasses
            default: value to return if the key is not found

        Returns:
            atrribute value or None: either the value of an attribute or whatever is specified as default, could be empty dict
        """
        if hasattr(self, key) == True:
            return getattr(self, key)
        return default

    def __getitem__(self, key):
        return getattr(self,key)

@dataclass
class InRW(InData):
    """second lowest layer of fio dict info within the read/write sections"""
    clat_ns: InData #: clat_ns: comletion latency data
    lat_ns: InData #: lat_ns: total latency data
    bw_min: float #: bw_min: variable for minimum bandwidth data
    bw_max: float #: bw_max: varible for maximum bandwidth data
    bw: float #: bw: variable for average bandwidth data
    bw_dev: float #: bw_dev: variable for bandwidth standard deviation
    iops_min: float #: iops_min: input output per second minimum data
    iops_max: float #: iops_max: input output per second maximum data
    iops: float #: iops: input output per second mean data
    iops_stddev: float #: iops_stddev: input output per second standard deviation

@dataclass
class InDisk(InData):
    """necessary disk info for graphing within the disk layer"""
    name: str #: name: device name data

@dataclass
class InJob(InData):
    """layer of fio data directly within the jobs layer"""
    read: InRW #: read: read data from fio job
    write: InRW #: write: write data from fio job
    latency_ns: dict #: latency_ns: latency nanosecond data from fio
    latency_us: dict #: latency_us: latency microsecond data from fio 
    latency_ms: dict #: latency_ms: latency millisecond data from fio
  
@dataclass
class JobDisk(InData):
    """top layer of fio data, root of the nested dataclasses"""
    jobs: List[InJob] #: jobs: every job within a fio output
    disk_util: List[InDisk] #: disk_util: every disk info section associated with the jobs

@dataclass
class FioBase:
    """Base class for defining graphing and parsing data from fio."""

    jsons = loadJsons() #: jsons (list): all valid fio outputs (as dicts) stored in a list

    mean: float = 0 #: mean: variable to store listed mean value from a section of the fio output
    min: float = 0 #: min: variable to store listed min value
    max: float = 0 #: max: variable to store listed max value
    std: float = 0 #: std: variable to store listed standard deviation value

    obj: JobDisk = None #: obj: nested dataclass converted from json dicts to handle data
    
    tag: str = "" #: tag: variable to store key tag for type of performance being tested (read or write)
    device: str = "" #: device: variable to store name of device being tested
    title: str = "" #: title: variable to combine all sections of the graph title together
    location: str = "" #: location: key tag of the section of data being graphed, defined distinctly per class
    titleTag: str = "" #: titleTag: general description of data being graphed appended at end of title
    xlbl: str = "" #: xlbl: x axis label for graph
    ylbl: str = "" #: ylbl: y axis label for graph
    style: str = BASE_STYLE #: style: graph style used as a parameter in the df.plot function (should be a valid pandas graphing style)
    df: pd.DataFrame = field(init = False) #: df: pandas dataframe to format and store data to be graphed
    
    def readWriteDevice(self, job, disk):
        """sets up information regarding the name of the device and the type of test (read or write)

        Args:
            job (InJob): one of the jobs within a json, from the obj dataclass
            disk (InDisk): one of the disk infos within a json, from the dicts list and should correspond to the job

        Returns:
            tag (str): the key used for the type of test, will be read or write
        """

        self.device  = disk[NAME_KEY]
        if job[WRITE_TITLE][BW_KEY] == 0:
            self.tag = READ_TITLE
        else:
            self.tag = WRITE_TITLE
            
        return self.tag
    
    def locate(self, job):
        """uses the location variable to return the proper dataclass of data from the job read/write section

        Args:
            job (InJob): one of the jobs within a json, should be from the jobs list

        Returns:
            dataclass within job holding the test data being graphed
        """
        return job[self.tag].get(self.location, {})
    
    def jsonParse(self, json):
        """configures jobs and disks from the processed json dict into a nested dataclass

        Args:
            json (dict): one of the json dicts within the jsons list
        """
        self.obj = from_dict(data_class = JobDisk, data = json)
        return

    def parse(self, data):
        """configures test data needed for graphing

        Args:
            data (dataclass): dataclass of needed test data, gotten from the locate method
        """
        self.mean = data.get(MEAN_KEY, None)
        self.min = data.get(MIN_KEY, None)
        self.max = data.get(MAX_KEY, None)
        self.std = data.get(STD_KEY, None)
        return

    def config(self):
        """creates a plot and configures its labeling and size

        Returns:
            ax: pointer to the created axis to be used outside the function
        """
        fig, ax = plt.subplots()
        fig.set_size_inches(FIGWIDTH, FIGHEIGHT)
        ax.set_xlabel(self.xlbl)
        ax.set_ylabel(self.ylbl)
        self.title = self.device + ' ' + self.tag + ' ' + self.titleTag
        ax.set_title(self.title)
        return ax
    
    def graph(self, ax):
        """plots the data to the created plot

        Args:
            ax: axis pointer, should be gained from the config method's output
        """
        self.df.plot(kind = self.style, ax = ax)
        return

    def saveGraph(self):
        """saves the graph to the device as a png"""
        plt.savefig(self.title + IMAGE_TAG, dpi = FIGDPI)
        return
    
    def closeFig(self):
        """closes the figure and resets the dataframe"""
        plt.clf()
        self.df = pd.DataFrame()
        return

    def autoGraph(self):
        """an automatic method to output all test graphs for all jsons within the directory"""
        for j in self.jsons:
            self.jsonParse(j)
            for job, disk in zip(self.obj.jobs, self.obj.disk_util):
                self.readWriteDevice(job, disk)
                self.parse(self.locate(job))

                ax = self.config()
                self.graph(ax)
                self.saveGraph()
                self.closeFig()
        return
    
    def outlier(self):
        """an optional method to filter outliers (defined as greater than OUTLIER_CO*stddev from the mean) from the data"""
        self.df.columns = self.df.columns.astype(int)
        columnList = list(self.df)
        columnList = filter(lambda x: x < self.mean + OUTLIER_CO*self.std and x > max(0, self.mean - OUTLIER_CO*self.std), columnList)
        self.df = self.df[columnList]
        return
    
@dataclass    
class ClatpGraph (FioBase):
    """child class for parsing and graphing percentile completion latency data"""
    xlbl: str = CLATP_X
    ylbl: str = CLATP_Y
    location: str = CLAT_KEY
    style: str = CLATP_STYLE
    titleTag: str = CLATP_TITLE

    def locate (self, job):
        """extended method that goes one layer lower from the CLAT section to its percentile section

        Args:
            job (InJob): one of the jobs from the jobs list

        Returns:
            dict: percentile section of the json
        """
        loc = super().locate(job)
        return loc.get(PERCENT_KEY, {})
    
    def parse (self, data):
        """extended method that also formats percentile data into the dataframe

        Args:
            data (dict): percentile data from the locate function
        """
        super().parse(data)
        self.df = pd.DataFrame([data])
        self.df.columns = self.df.columns.astype(float)
        self.df = self.df.transpose()
        return
    
@dataclass
class LatpGraph (FioBase):
    """child class for parsing and graphing percentile latency data"""
    xlbl: str = LATP_X
    ylbl: str = LATP_Y
    location: str = LAT_KEY
    style: str = LATP_STYLE
    titleTag: str = LATP_TITLE
    
    def locate (self, job):
        """since this data is in the outermost layer of the job dataclass, job is simply returned

        Args:
            job (InJob): one of the jobs from the jobs list

        Returns:
            job (InJob): same as the arg 
        """
        return job
    
    def parse (self, data):
        """functionality is extended to format dataframe with percentile data
        
        Args:
            data (InJob): dict from the locate method, in this case just job
        """
        lat = super().locate(data)
        super().parse(lat)

        dict_list = [data[LATNS_KEY], data[LATUS_KEY], data[LATMS_KEY]]
        self.df = pd.DataFrame(dict_list)
        return
    
    def graph(self, ax):
        """overload to add bar labeling
        
        Args:
            ax: pointer to figure axis to be graphed on
        """
        def isZero(val):
            """
            Args:
                val (float): one of the datapoints
            
            Returns:
                str: '' if val is 0, "val%" with 2 decimal places otherwise
            """
            if val == 0:
                return ''
            return (str(round(val, 2)) + '%')
        
        self.df.plot(kind = self.style, width = 1, ax = ax)
        ax.set_xticklabels([LATNS_KEY,LATUS_KEY,LATMS_KEY])
        plt.xticks(rotation = "horizontal")
        for containers in ax.containers:
            ax.bar_label(containers, fmt = lambda x: isZero(x), padding = PAD, fontsize = FSIZE)
        return

@dataclass
class ClathGraph (FioBase):
    """child class for parsing and graphing histogram completion latency data"""
    xlbl: str = CLATH_X
    ylbl: str = CLATH_Y
    location: str = CLAT_KEY
    style: str = CLATH_STYLE
    titleTag: str = CLATH_TITLE

    def parse (self, data):
        """extended to format dataframe with Clat data, removes outliers
        
        Args:
            data (InData): dict outputted from locate method
        """
        super().parse(data)
        self.df = pd.DataFrame([data[BIN_KEY]])
        self.outlier()
        self.df = self.df.transpose()
        return

@dataclass
class BwGraph (FioBase):
    """child class for parsing and graphing bandwidth data"""
    xlbl: str = BW_X
    ylbl: str = BW_Y
    titleTag: str = BW_TITLE

    def locate(self, job):
        """bandwidth data is directly within the read/write InRW layer, so only returns that
        
        Args:
            job (InJob): job from the jobs list

        Returns:
            InRW: read or write dataclass within job
        """
        return job[self.tag]
    
    def parse(self, data):
        """overloaded since bandwidth has its own keys for mean, min, max, and dev
        
        Args:
            data (InRW): dataclass output from locate
        """
        self.mean = data.get(BW_KEY, None)
        self.min = data.get(BWMIN_KEY, None)
        self.max = data.get(BWMAX_KEY, None)
        self.dev = data.get(BWDEV_KEY, None)
        return
    
    def graph(self, ax):
        """overloaded to graph specifically in a custom error bar style
        
        Args:
            ax: pointer to axis to be graphed on, returned from config
        """
        yerrs = np.atleast_2d([self.mean-self.min,self.max-self.mean]).T
        plt.errorbar('',self.mean, yerr=yerrs, capsize = 6)
        plt.errorbar('',self.mean,self.dev, fmt = "ok", lw = 5)
        return
    
@dataclass
class IopsGraph (BwGraph):
    """child class for parsing and graphing input output per second data"""
    xlbl: str = IOPS_X
    ylbl: str = IOPS_Y
    titleTag: str = IOPS_TITLE
    
    def parse(self, data):
        """has specific keys for data, so overloaded with said keys

        Args:
            data (InRW): output from the locate method
        """        
        self.mean = data.get(IOPS_KEY, None)
        self.min = data.get(IOPSMIN_KEY, None)
        self.max = data.get(IOPSMAX_KEY, None)
        self.dev = data.get(IOPSDEV_KEY, None)
        return
    
if __name__ == "__main__":
    
    clatp = ClatpGraph()
    clath = ClathGraph()
    latp = LatpGraph()
    bw = BwGraph()
    iops = IopsGraph()

    clatp.autoGraph()
    clath.autoGraph()
    latp.autoGraph()
    bw.autoGraph()
    iops.autoGraph()