# coding: utf-8

from __future__ import absolute_import

from flask import json
from six import BytesIO

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.deleted import Deleted  # noqa: E501
from swagger_server.models.user import User  # noqa: E501
from swagger_server.models.user_create import UserCreate  # noqa: E501
from swagger_server.models.user_page import UserPage  # noqa: E501
from swagger_server.models.user_update import UserUpdate  # noqa: E501
from swagger_server.test import BaseTestCase


class TestUsersController(BaseTestCase):
    """UsersController integration test stubs"""

    def test_create_user(self):
        """Test case for create_user

        Créer un utilisateur
        """
        body = UserCreate()
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/users',
            method='POST',
            data=json.dumps(body),
            headers=headers,
            content_type='application/json')
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_delete_user(self):
        """Test case for delete_user

        Supprimer un utilisateur
        """
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/users/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='DELETE',
            headers=headers)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_get_user(self):
        """Test case for get_user

        Consulter un utilisateur
        """
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr'),
                   ('if_none_match', 'if_none_match_example')]
        response = self.client.open(
            '/users/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='GET',
            headers=headers)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_list_users(self):
        """Test case for list_users

        Lister les utilisateurs
        """
        query_string = [('page', 2),
                        ('limit', 100),
                        ('offset', 1),
                        ('sort', 'sort_example'),
                        ('direction', 'direction_example'),
                        ('q', 'q_example'),
                        ('organization', 'organization_example'),
                        ('title', 'title_example')]
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr'),
                   ('if_none_match', 'if_none_match_example')]
        response = self.client.open(
            '/users',
            method='GET',
            headers=headers,
            query_string=query_string)
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))

    def test_update_user(self):
        """Test case for update_user

        Modifier les champs fournis sauf email
        """
        body = UserUpdate()
        headers = [('x_api_version', 'x_api_version_example'),
                   ('accept_language', 'fr')]
        response = self.client.open(
            '/users/{id}'.format(id='38400000-8cf0-11bd-b23e-10b96e4ef00d'),
            method='PATCH',
            data=json.dumps(body),
            headers=headers,
            content_type='application/json')
        self.assert200(response,
                       'Response body is : ' + response.data.decode('utf-8'))


if __name__ == '__main__':
    import unittest
    unittest.main()
