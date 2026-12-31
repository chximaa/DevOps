import connexion
import six

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.deleted import Deleted  # noqa: E501
from swagger_server.models.model import Model  # noqa: E501
from swagger_server.models.model_input import ModelInput  # noqa: E501
from swagger_server.models.model_page import ModelPage  # noqa: E501
from swagger_server.models.model_update import ModelUpdate  # noqa: E501
from swagger_server import util


def create_model(body, x_api_version=None, accept_language=None):  # noqa: E501
    """Créer un modèle

     # noqa: E501

    :param body: 
    :type body: dict | bytes
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str

    :rtype: Model
    """
    if connexion.request.is_json:
        body = ModelInput.from_dict(connexion.request.get_json())  # noqa: E501
    return 'do some magic!'


def delete_model(id, x_api_version=None, accept_language=None):  # noqa: E501
    """Supprimer un modèle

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


def get_model(id, x_api_version=None, accept_language=None, if_none_match=None):  # noqa: E501
    """Consulter un modèle

     # noqa: E501

    :param id: Identifiant de la ressource.
    :type id: 
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str
    :param if_none_match: ETag reçu lors du dernier GET.
    :type if_none_match: str

    :rtype: Model
    """
    return 'do some magic!'


def list_models(x_api_version=None, accept_language=None, if_none_match=None, page=None, limit=None, offset=None, sort=None, direction=None, q=None, framework=None, owner=None):  # noqa: E501
    """Lister les modèles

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
    :param sort: Défaut : publishDate
    :type sort: str
    :param direction: Ordre croissant par défaut.
    :type direction: str
    :param q: Recherche sans distinction de casse : nom ou description
    :type q: str
    :param framework: Framework exact.
    :type framework: str
    :param owner: UUID du propriétaire.
    :type owner: 

    :rtype: ModelPage
    """
    return 'do some magic!'


def update_model(body, id, x_api_version=None, accept_language=None):  # noqa: E501
    """Modifier les champs fournis sauf owner

     # noqa: E501

    :param body: 
    :type body: dict | bytes
    :param id: Identifiant de la ressource.
    :type id: 
    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str

    :rtype: Model
    """
    if connexion.request.is_json:
        body = ModelUpdate.from_dict(connexion.request.get_json())  # noqa: E501
    return 'do some magic!'
