import connexion
import six

from swagger_server.models.api_error import ApiError  # noqa: E501
from swagger_server.models.version import Version  # noqa: E501
from swagger_server import util


def get_version(x_api_version=None, accept_language=None, if_none_match=None):  # noqa: E501
    """Découvrir la version et les collections

     # noqa: E501

    :param x_api_version: Version par en-tête sur les chemins sans préfixe. Seule la version 2 est disponible.
    :type x_api_version: str
    :param accept_language: Langue des messages et dates : fr ou en (défaut serveur : en).
    :type accept_language: str
    :param if_none_match: ETag reçu lors du dernier GET.
    :type if_none_match: str

    :rtype: Version
    """
    return 'do some magic!'
