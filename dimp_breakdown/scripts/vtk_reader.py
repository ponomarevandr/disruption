import numpy as np
from vtk import vtkXMLImageDataReader
from vtk.util.numpy_support import vtk_to_numpy

from glob import glob
import os.path


class VTKReader:
    def __init__(self, content_dir):
        self.content_dir = content_dir
        self.files = []
        self.names = []
        self.data = {}

    def _detect_files(self):
        self.files = glob(os.path.join(self.content_dir, 'out_*[0-9].vti'))
        print('Detected {} vti files'.format(len(self.files)))
        self.files = sorted([(len(file_name), file_name) for file_name in self.files])
        self.files = [file_name for (_, file_name) in self.files]

    def _read_array(self, output, name):
        array_vtk = output.GetCellData().GetArray(name)
        dims = np.array(output.GetDimensions())
        array_np = vtk_to_numpy(array_vtk).reshape(dims - 1, order='F')
        return array_np

    def _stack_arrays(self):
        for name in self.data:
            self.data[name] = np.stack(self.data[name])

    def _load(self):
        self.data.clear()
        for name in self.names:
            self.data[name] = []
        for file in self.files:
            reader = vtkXMLImageDataReader()
            reader.SetFileName(file)
            reader.Update()
            output = reader.GetOutput()
            for name in self.names:
                array = self._read_array(output, name)
                self.data[name].append(array)
        self._stack_arrays()

    def _find_all_names(self):
        self.names = []
        reader = vtkXMLImageDataReader()
        reader.SetFileName(self.files[0])
        reader.Update()
        output = reader.GetOutput()
        cell_data = output.GetCellData()
        arrays_number = cell_data.GetNumberOfArrays()
        for i in range(arrays_number):
            self.names.append(cell_data.GetArrayName(i))
        print('Found {} array names. Extracting...'.format(len(self.names)))

    def load_all(self):
        self._detect_files()
        if not self.files:
            print('Error: no files detected!')
            return
        self._find_all_names()
        self._load()
        print('Loading done!')

    def load(self, names):
        self._detect_files()
        if not self.files:
            print('Error: no files detected!')
            return
        self.names = names
        print('Extracting {} arrays...'.format(len(self.names)))
        self._load()
        print('Loading done!')
