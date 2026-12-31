import connexion
import six

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.deleted import Deleted  # noqa: E501
from swagger_server.models.user import User  # noqa: E501
from swagger_server.models.user_create import UserCreate  # noqa: E501
from swagger_server.models.user_page import UserPage  # noqa: E501
from swagger_server.models.user_update import UserUpdate  # noqa: E501
from swagger_server import util


def create_user(body, x_api_version=None, accept_language=None):  # noqa: E501
    """Créer un utilisateur

     # noqa: E501

    :param body: 
    :type body: dict | bytes
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str

    :rtype: User
    """
    if connexion.request.is_json:
        body = UserCreate.from_dict(connexion.request.get_json())  # noqa: E501
    return 'do some magic!'


def delete_user(id, x_api_version=None, accept_language=None):  # noqa: E501
    """Supprimer un utilisateur

     # noqa: E501

    :param id: Identifiant de la ressource.
    :type id: 
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str

    :rtype: Deleted
    """
    return 'do some magic!'


def get_user(id, x_api_version=None, accept_language=None, if_none_match=None):  # noqa: E501
    """Consulter un utilisateur

     # noqa: E501

    :param id: Identifiant de la ressource.
    :type id: 
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str
    :param if_none_match: ETag reçu lors du dernier GET.
    :type if_none_match: str

    :rtype: User
    """
    return 'do some magic!'


def list_users(x_api_version=None, accept_language=None, if_none_match=None, page=None, limit=None, offset=None, sort=None, direction=None, q=None, organization=None, title=None):  # noqa: E501
    """Lister les utilisateurs

     # noqa: E501

    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str
    :param if_none_match: ETag reçu lors du dernier GET.
    :type if_none_match: str
    :param page: Numéro à partir de 1, incompatible avec offset.
    :type page: int
    :param limit: Taille de la fenêtre.
    :type limit: int
    :param offset: Nombre de lignes à ignorer, sans page.
    :type offset: int
    :param sort: Défaut : registerDate
    :type sort: str
    :param direction: Ordre croissant par défaut.
    :type direction: str
    :param q: Recherche sans distinction de casse : prénom, nom ou organisation
    :type q: str
    :param organization: Organisation exacte.
    :type organization: str
    :param title: Civilité exacte.
    :type title: str

    :rtype: UserPage
    """
    return 'do some magic!'


def update_user(body, id, x_api_version=None, accept_language=None):  # noqa: E501
    """Modifier les champs fournis sauf email

     # noqa: E501

    :param body: 
    :type body: dict | bytes
    :param id: Identifiant de la ressource.
    :type id: 
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str

    :rtype: User
    """
    if connexion.request.is_json:
        body = UserUpdate.from_dict(connexion.request.get_json())  # noqa: E501
    return 'do some magic!'
