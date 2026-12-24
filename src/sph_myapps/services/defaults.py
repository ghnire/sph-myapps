import json

from plone.restapi.services import Service
from plone.registry.interfaces import IRegistry
from zope.component import getUtility
from Products.CMFCore.utils import getToolByName
from sph_myapps.app_catalog import get_accessible_app_uids


class MyAppsDefaultsGet(Service):
    """Return the centrally configured default App UIDs."""

    def reply(self):
        membership = getToolByName(self.context, "portal_membership")

        if membership.isAnonymousUser():
            self.request.response.setStatus(401)
            return {
                "error": {
                    "type": "Unauthorized",
                    "message": "Authentication required.",
                }
            }

        registry = getUtility(IRegistry)
        stored = registry.get("sph_myapps.default_app_uids", "[]")

        try:
            app_uids = json.loads(stored)
        except (ValueError, TypeError):
            self.request.response.setStatus(500)
            return {
                "error": {
                    "type": "InternalServerError",
                    "message": "Invalid default Apps configuration.",
                }
            }

        if (
            not isinstance(app_uids, list)
            or any(not isinstance(uid, str) for uid in app_uids)
        ):
            self.request.response.setStatus(500)
            return {
                "error": {
                    "type": "InternalServerError",
                    "message": "Invalid default Apps configuration.",
                }
            }

        return {
            "app_uids": get_accessible_app_uids(self.context, app_uids),
        }