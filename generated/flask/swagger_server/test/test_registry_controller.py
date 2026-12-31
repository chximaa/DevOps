# coding: utf-8

from __future__ import absolute_import

from flask import json
from six import BytesIO

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.version import Version  # noqa: E501
from swagger_server.test import BaseTestCase


class TestRegistryController(BaseTestCase):
    """RegistryController integration test stubs"""

    def test_get_version(self):
        """Test case for get_version

        Découvrir la version et les collections
        """
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr'),
                   ('if_none_match', 'if_none_match_example')]
        response = self.client.open(
            '/version',
            method='GET',
            headers=headers)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))


if __name__ == '__main__':
    import unittest
    unittest.main()
