# coding: utf-8

import sys
from setuptools import setup, find_packages

NAME = "swagger_server"
VERSION = "1.0.0"
# To install the library, run the following
#
# python setup.py install
#
# prerequisite: setuptools
# http://pypi.python.org/pypi/setuptools

REQUIRES = [
    "connexion",
    "swagger-ui-bundle>=0.0.2"
]

setup(
    name=NAME,
    version=VERSION,
    description="Registre de modèles ML",
    author_email="",
    url="",
    keywords=["Swagger", "Registre de modèles ML"],
    install_requires=REQUIRES,
    packages=find_packages(),
    package_data={'': ['swagger/swagger.yaml']},
    include_package_data=True,
    entry_points={
        'console_scripts': ['swagger_server=swagger_server.__main__:main']},
    long_description="""\
    Choisir /v2 ou / avec X-API-Version: 2. Les anciennes URL sans en-tête pointent sur la v2. Sélectionner JSON ou XML via Accept. Exemple : application/xml;q&#x3D;0.9, application/json;q&#x3D;0.4. Pour les GET, utiliser curl avec Accept-Encoding: gzip;q&#x3D;0.8, deflate;q&#x3D;1 (en-tête géré par le navigateur). Le cache privé doit revalider son ETag. Les liens relatifs indiquent la méthode HTTP. CORS par défaut : http://localhost:5173 et http://localhost:3000. Les dates d’entrée sont ISO. GraphQL est distinct de REST : voir /graphiql.
    """
)
