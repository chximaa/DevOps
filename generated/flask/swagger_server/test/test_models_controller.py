# coding: utf-8

from __future__ import absolute_import

from flask import json
from six import BytesIO

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.deleted import Deleted  # noqa: E501
from swagger_server.models.model import Model  # noqa: E501
from swagger_server.models.model_input import ModelInput  # noqa: E501
from swagger_server.models.model_page import ModelPage  # noqa: E501
from swagger_server.models.model_update import ModelUpdate  # noqa: E501
from swagger_server.test import BaseTestCase


class TestModelsController(BaseTestCase):
    """ModelsController integration test stubs"""

    def test_create_model(self):
        """Test case for create_model

        Créer un modèle
        """
        body = ModelInput()
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/models',
            method='POST',
            data=json.dumps(body),
            headers=headers,
            content_type='application/json')
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_delete_model(self):
        """Test case for delete_model

        Supprimer un modèle
        """
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/models/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='DELETE',
            headers=headers)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_get_model(self):
        """Test case for get_model

        Consulter un modèle
        """
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr'),
                   ('if_none_match', 'if_none_match_example')]
        response = self.client.open(
            '/models/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='GET',
            headers=headers)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_list_models(self):
        """Test case for list_models

        Lister les modèles
        """
        query_string = [('page', 2),
                        ('limit', 100),
                        ('offset', 1),
                        ('sort', 'sort_example'),
                        ('direction', 'direction_example'),
                        ('q', 'q_example'),
                        ('framework', 'framework_example'),
                        ('owner', '38400000-8cf0-11bd-b23e-10b96e4ef00d')]
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr'),
                   ('if_none_match', 'if_none_match_example')]
        response = self.client.open(
            '/models',
            method='GET',
            headers=headers,
            query_string=query_string)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_update_model(self):
        """Test case for update_model

        Modifier les champs fournis sauf owner
        """
        body = ModelUpdate()
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/models/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='PATCH',
            data=json.dumps(body),
            headers=headers,
            content_type='application/json')
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))


if __name__ == '__main__':
    import unittest
    unittest.main()
