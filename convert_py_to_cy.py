import glob
import os
from distutils.core import setup

from Cython.Build import cythonize

path_project = "/home/cuongth/money/export_cv/EntitiesExtractor"


def getListOfFiles(dirName):
    listOfFile = os.listdir(dirName)
    allFiles = list()
    # Iterate over all the entries
    for entry in listOfFile:
        # Create full path
        fullPath = os.path.join(dirName, entry)
        # If entry is a directory then get the list of files in this directory
        if os.path.isdir(fullPath):
            allFiles = allFiles + getListOfFiles(fullPath)
        else:
            if (fullPath.find(".py") != -1) and (fullPath.find(".pyc") == -1):  # file python
                allFiles.append(fullPath)
    return allFiles


def get_delete_files(dirName):
    listOfFile = glob.glob(dirName + "/*")
    allFiles = glob.glob(dirName + "/*.c") + glob.glob(dirName + "/*.o") + glob.glob(
        dirName + "/*.py") + glob.glob(
        dirName + "/*.pyc") + glob.glob(dirName + "/*.html")
    # Iterate over all the entries
    for entry in listOfFile:
        # Create full path
        fullPath = os.path.join(dirName, entry)
        # If entry is a directory then get the list of files in this directory
        if os.path.isdir(fullPath):
            allFiles = allFiles + get_delete_files(fullPath)
    return allFiles


allPyFiles = getListOfFiles(path_project)  # lay cac file py
setup(
    ext_modules=cythonize(allPyFiles)
)
allPyFiles = get_delete_files(path_project)  # xoa cac file py, pyc, .c , .html , .o
for i in allPyFiles:
    os.remove(i)
print(allPyFiles)
