import unittest
from unittest.mock import patch

import numpy as np

from plico_interferometer.client.interferometer_WCF_client import \
    InterferometerWCFClient
from plico_interferometer.devices.WCF_interface_for_4SightFocus import \
    WCFInterfacer


class TestInterferometerWCFClient(unittest.TestCase):

    def assert_wavefront(self, width, height, frames, expected):
        responses = [
            {'Width': width, 'Height': height, 'PixelSizeInMicrons': 5,
             'Data': frame}
            for frame in frames
        ]
        with patch.object(WCFInterfacer, '_readJsonData',
                          side_effect=responses):
            client = InterferometerWCFClient('localhost', 0)
            result = client.wavefront(how_many=len(frames))

        self.assertEqual(result.shape, (height, width))
        np.testing.assert_array_equal(result.mask, np.isnan(expected))
        np.testing.assert_allclose(result.filled(np.nan),
                                   np.array(expected) * 632.8e-9, rtol=1e-6)

    def test_rectangular_frame(self):
        self.assert_wavefront(3, 2, [[1, 2, 3, 4, np.nan, 6]],
                              [[1, 2, 3], [4, np.nan, 6]])

    def test_rectangular_average(self):
        self.assert_wavefront(2, 3, [[1, 2, 3, np.nan, np.nan, 6],
                                     [5, np.nan, 7, np.nan, 9, 10]],
                              [[3, 2], [5, np.nan], [9, 8]])

    def test_square_frame(self):
        self.assert_wavefront(2, 2, [[1, 2, 3, 4]], [[1, 2], [3, 4]])
